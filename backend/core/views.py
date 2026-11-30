"""REST API views for Kisan Kural."""
import re

from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from core.models import INTENTS, CallbackTicket, Correction, Farmer, Query, Reminder
from core.serializers import CallbackTicketSerializer, CorrectionSerializer, ReminderSerializer
from core.services import mandi, organic, reminders, responder, sarvam, vision, weather
from core.services.phrases import CROPS, TOPICS, lang_or_default, t

VALID_INTENTS = {k for k, _ in INTENTS if k != "unclear"}


def _as_bool(val):
    if isinstance(val, bool):
        return val
    return str(val or "").strip().lower() in ("1", "true", "yes", "on")


def _get_farmer(device_id, lang="ta"):
    if not device_id:
        return None
    farmer, _ = Farmer.objects.get_or_create(
        device_id=str(device_id)[:64],
        defaults={"language": lang_or_default(lang)},
    )
    return farmer


@api_view(["GET"])
def health(request):
    return Response({
        "status": "ok",
        "sarvam_enabled": sarvam.enabled(),
        "weather_live": bool(settings.WEATHER_API_KEY),
        "mandi_live": bool(settings.MANDI_API_KEY),
        "vision_enabled": vision.enabled(),
        "call_center_number": settings.CALL_CENTER_NUMBER,
        "districts": mandi.districts(),
        "crops": list(mandi.CROPS),
    })


@api_view(["POST"])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def query_view(request):
    data = request.data
    photo = request.FILES.get("photo")
    result = responder.handle_query(
        transcript=data.get("transcript", ""),
        confidence=data.get("confidence", 1.0),
        language=data.get("language", "ta"),
        district=data.get("district", ""),
        device_id=data.get("device_id", ""),
        photo=photo,
        confirmed=_as_bool(data.get("confirmed", False)),
        attempt=data.get("attempt", 1),
        forced_intent=data.get("forced_intent") or None,
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def stt_view(request):
    audio = request.FILES.get("audio") or request.FILES.get("file")
    lang = request.data.get("language", "ta")
    if audio is None:
        return Response({"error": "audio file is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        res = sarvam.speech_to_text(audio, lang=lang_or_default(lang))
        return Response({"fallback": False, **res})
    except sarvam.SarvamUnavailable as exc:
        return Response({
            "fallback": True,
            "reason": str(exc),
            "transcript": "",
            "confidence": 0.0,
        })


@api_view(["POST"])
def tts_view(request):
    text = (request.data.get("text") or "").strip()
    lang = lang_or_default(request.data.get("language", "ta"))
    if not text:
        return Response({"error": "text is required"}, status=status.HTTP_400_BAD_REQUEST)
    return Response(sarvam.speak_payload(text, lang))


@api_view(["GET"])
def mandi_prices_view(request):
    crop = (request.query_params.get("crop") or "tomato").strip().lower()
    if crop not in mandi.AGMARK_COMMODITY:
        return Response(
            {"error": f"unknown crop '{crop}'", "valid_crops": list(mandi.AGMARK_COMMODITY.keys())},
            status=status.HTTP_400_BAD_REQUEST,
        )
    lang = lang_or_default(request.query_params.get("lang", "ta"))
    try:
        limit = max(1, min(10, int(request.query_params.get("limit", 3))))
    except (TypeError, ValueError):
        limit = 3
    district_param = (request.query_params.get("district") or "").strip()
    if district_param:
        resolved = mandi.resolve_district(district_param)
        if not resolved:
            return Response(
                {"error": f"unknown district '{district_param}'", "valid_districts": mandi.districts()},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payload = mandi.get_prices(resolved, crop, limit=limit, lang=lang)
        payload["crop_labels"] = CROPS[crop]
        return Response(payload)

    # No district filter: return all districts (3 nearest mandis per district).
    by_district = {}
    all_mandis = []
    any_demo = True
    source = "demo"
    date_str = None
    for dist in mandi.districts():
        res = mandi.get_prices(dist, crop, limit=limit, lang=lang)
        by_district[dist] = res["mandis"]
        all_mandis.extend(res["mandis"])
        any_demo = any_demo and bool(res.get("demo"))
        source = res.get("source", source)
        date_str = res.get("date", date_str)
    return Response({
        "district": "all",
        "crop": crop,
        "crop_labels": CROPS[crop],
        "date": date_str,
        "unit": "quintal",
        "demo": any_demo,
        "source": source,
        "mandis": all_mandis,
        "by_district": by_district,
    })


@api_view(["GET"])
def weather_view(request):
    district_param = (request.query_params.get("district") or "Coimbatore").strip()
    resolved = mandi.resolve_district(district_param)
    if not resolved:
        return Response(
            {"error": f"unknown district '{district_param}'", "valid_districts": mandi.districts()},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        days = max(1, min(5, int(request.query_params.get("days", 2))))
    except (TypeError, ValueError):
        days = 2
    payload = weather.get_forecast(resolved, days=days)
    payload["available_districts"] = mandi.districts()
    return Response(payload)


@api_view(["GET", "POST"])
def reminders_view(request):
    if request.method == "GET":
        qs = Reminder.objects.all()
        device_id = (request.query_params.get("device_id") or "").strip()
        if device_id:
            qs = qs.filter(farmer__device_id=device_id)
        return Response({"reminders": ReminderSerializer(qs, many=True).data})

    data = request.data
    lang = lang_or_default(data.get("language", "ta"))
    farmer = _get_farmer(data.get("device_id", ""), lang)
    transcript = (data.get("transcript") or "").strip()
    if transcript:
        parsed = reminders.parse_reminder(transcript)
        task = (data.get("task") or parsed["task"]).strip()
        due_at = parsed["due_at"]
    else:
        task = (data.get("task") or "").strip()
        due_str = (data.get("due_at") or "").strip()
        due_at = parse_datetime(due_str) if due_str else None
        if not task or due_at is None:
            return Response(
                {"error": "provide transcript or both task and due_at"},
                status=status.HTTP_400_BAD_REQUEST,
            )
    rem = Reminder.objects.create(farmer=farmer, task=task[:200], due_at=due_at, language=lang)
    return Response({"reminder": ReminderSerializer(rem).data}, status=status.HTTP_201_CREATED)


@api_view(["DELETE"])
def reminder_detail_view(request, pk):
    rem = get_object_or_404(Reminder, pk=pk)
    rem.delete()
    return Response({"deleted": True, "id": pk}, status=status.HTTP_200_OK)


@api_view(["POST"])
def corrections_view(request):
    data = request.data
    lang = lang_or_default(data.get("language", "ta"))
    phrase = (data.get("phrase") or "").strip()
    wrong_intent = (data.get("wrong_intent") or "unclear").strip()
    correct_intent = (data.get("correct_intent") or "").strip()
    if correct_intent not in VALID_INTENTS:
        return Response(
            {"error": "correct_intent must be one of disease, price, weather, reminder"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if wrong_intent not in {k for k, _ in INTENTS}:
        wrong_intent = "unclear"
    query_obj = None
    query_id = data.get("query_id")
    if query_id:
        query_obj = Query.objects.filter(pk=query_id).first()
        if query_obj and not phrase:
            phrase = query_obj.transcript
    if not phrase:
        return Response({"error": "phrase or query_id with transcript is required"}, status=status.HTTP_400_BAD_REQUEST)

    farmer = _get_farmer(data.get("device_id", ""), lang)
    corr = Correction.objects.create(
        phrase=phrase,
        wrong_intent=wrong_intent,
        correct_intent=correct_intent,
        language=lang,
        farmer=farmer,
        query=query_obj,
    )
    confirmation = t("correction_saved", lang, topic=TOPICS[correct_intent][lang])
    reanswered = None
    if _as_bool(data.get("reanswer", True)):
        reanswered = responder.handle_query(
            transcript=phrase,
            confidence=1.0,
            language=lang,
            device_id=data.get("device_id", ""),
            forced_intent=correct_intent,
        )
    return Response(
        {
            "correction": CorrectionSerializer(corr).data,
            "confirmation": confirmation,
            "speech": sarvam.speak_payload(confirmation, lang),
            "reanswered": reanswered,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "POST"])
def callback_view(request):
    if request.method == "GET":
        qs = CallbackTicket.objects.all()
        return Response({"tickets": CallbackTicketSerializer(qs, many=True).data})

    data = request.data
    lang = lang_or_default(data.get("language", "ta"))
    phone = (data.get("phone_number") or "").strip()
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 7:
        return Response(
            {"error": "valid phone_number with at least 7 digits is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    farmer = _get_farmer(data.get("device_id", ""), lang)
    if farmer and farmer.phone_number != phone[:16]:
        farmer.phone_number = phone[:16]
        farmer.save(update_fields=["phone_number"])

    query_obj = Query.objects.filter(pk=data.get("query_id")).first() if data.get("query_id") else None
    rem_obj = Reminder.objects.filter(pk=data.get("reminder_id")).first() if data.get("reminder_id") else None
    kwargs = {
        "farmer": farmer,
        "phone_number": phone[:16],
        "reason": (data.get("reason") or ("reminder" if rem_obj else "unclear"))[:40],
        "note": (data.get("note") or "")[:500],
        "query": query_obj,
        "reminder": rem_obj,
    }
    if rem_obj is not None:
        kwargs["due_by"] = rem_obj.due_at
    ticket = CallbackTicket.objects.create(**kwargs)

    if rem_obj is not None:
        date_text, time_text = reminders.format_due(rem_obj.due_at, lang)
        answer = t("callback_scheduled", lang, when=f"{date_text} {time_text}", phone=ticket.phone_number)
    else:
        answer = t("callback_done", lang, phone=ticket.phone_number)

    return Response(
        {
            "ticket": CallbackTicketSerializer(ticket).data,
            "answer": answer,
            "speech": sarvam.speak_payload(answer, lang),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def organic_guide_view(request):
    lang = lang_or_default(request.query_params.get("lang", "ta"))
    category = request.query_params.get("category")
    return Response(organic.get_organic_guide(lang=lang, category=category))
