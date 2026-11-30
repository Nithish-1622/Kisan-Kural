"""Orchestrates query handling across safety, confidence, photos, intents, and TTS."""
import re

from django.conf import settings

from core.models import Farmer, Query, Reminder

DOSAGE_RE = re.compile(r"\b\d+\s*(ml|g|gm|kg|l)\b", re.IGNORECASE)

from . import intent, knowledge, mandi, reminders, safety, sarvam, vision, weather
from .phrases import (
    CONDITIONS,
    CROPS,
    DAY_WORDS,
    DEFAULT_DISTRICT,
    DISTRICT_KEYWORDS,
    DISTRICT_NAMES,
    TOPICS,
    lang_or_default,
    t,
)
from .text import matched_keywords


def detect_district(text="", explicit_district="", farmer=None, lang="ta"):
    for district, words in DISTRICT_KEYWORDS.items():
        if matched_keywords(words, text):
            return district
    resolved = mandi.resolve_district(explicit_district)
    if resolved:
        return resolved
    if farmer and farmer.district:
        resolved = mandi.resolve_district(farmer.district)
        if resolved:
            return resolved
    return DEFAULT_DISTRICT.get(lang, "Coimbatore")


def _serialize_reminder(rem, lang):
    date_text, time_text = reminders.format_due(rem.due_at, lang)
    return {
        "id": rem.id,
        "task": rem.task,
        "due_at": rem.due_at.isoformat(),
        "date_text": date_text,
        "time_text": time_text,
        "status": rem.status,
        "language": rem.language,
    }


def _topic_list(lang):
    return [{"id": k, "label": v[lang]} for k, v in TOPICS.items()]


def _ensure_question(text, lang):
    text = (text or "").strip()
    if not text.endswith(("?", "？")):
        return f"{text} {t('closing', lang)}".strip()
    return text


def handle_query(
    transcript="",
    confidence=1.0,
    language="ta",
    district="",
    device_id="",
    photo=None,
    confirmed=False,
    attempt=1,
    forced_intent=None,
):
    lang = lang_or_default(language)
    transcript = (transcript or "").strip()
    try:
        confidence = max(0.0, min(1.0, float(confidence)))
    except (TypeError, ValueError):
        confidence = 1.0
    try:
        attempt = max(1, int(attempt))
    except (TypeError, ValueError):
        attempt = 1

    farmer = None
    if device_id:
        farmer, _ = Farmer.objects.get_or_create(
            device_id=str(device_id)[:64],
            defaults={"language": lang},
        )
        update_fields = []
        if farmer.language != lang:
            farmer.language = lang
            update_fields.append("language")
        explicit_resolved = mandi.resolve_district(district)
        if explicit_resolved and farmer.district != explicit_resolved:
            farmer.district = explicit_resolved
            update_fields.append("district")
        if update_fields:
            farmer.save(update_fields=update_fields)

    resolved_district = detect_district(transcript, district, farmer, lang)

    def _finish(
        answer,
        chosen_intent="unclear",
        intent_source="none",
        status="answered",
        data=None,
        reminder_obj=None,
        safety_alert=False,
        needs_confirmation=False,
        offer_callback=False,
        offer_reminder_callback=False,
        needs_correction=False,
        photo_analyzed=False,
        demo=False,
        save_photo=True,
    ):
        answer_text = _ensure_question(answer, lang)
        query = Query.objects.create(
            farmer=farmer,
            transcript=transcript,
            confidence=confidence,
            intent=chosen_intent,
            answer=answer_text,
            language=lang,
            status=status,
            safety_alert=safety_alert,
            photo=photo if (photo is not None and save_photo) else None,
        )
        if reminder_obj is not None and reminder_obj.source_query_id is None:
            reminder_obj.source_query = query
            reminder_obj.save(update_fields=["source_query"])

        photo_url = query.photo.url if query.photo else None
        return {
            "query_id": query.id,
            "status": status,
            "transcript": transcript,
            "confidence": confidence,
            "intent": chosen_intent,
            "intent_source": intent_source,
            "language": lang,
            "district": resolved_district,
            "answer": answer_text,
            "speech": sarvam.speak_payload(answer_text, lang),
            "data": data or {},
            "reminder": _serialize_reminder(reminder_obj, lang) if reminder_obj else None,
            "safety_alert": safety_alert,
            "call_center_number": settings.CALL_CENTER_NUMBER if safety_alert else None,
            "needs_confirmation": needs_confirmation,
            "offer_callback": offer_callback,
            "offer_reminder_callback": offer_reminder_callback,
            "needs_correction": needs_correction,
            "topics": _topic_list(lang),
            "photo_url": photo_url,
            "photo_analyzed": photo_analyzed,
            "demo": demo,
            "bhojpuri_voice_note": lang == "bho",
        }

    # 1. Safety check comes first.
    safety_res = safety.check_safety(transcript)
    if safety_res["alert"]:
        answer = f"{t('safety', lang, cc=settings.CALL_CENTER_NUMBER)} {t('safety_question', lang)}"
        return _finish(
            answer=answer,
            chosen_intent="unclear",
            intent_source="safety",
            status="safety_alert",
            data={"reasons": safety_res["reasons"], "matched": safety_res["matched"]},
            safety_alert=True,
        )

    # 2. Empty / too quiet utterance without a photo.
    if not transcript and photo is None:
        if attempt >= 2:
            return _finish(
                answer=t("callback_offer", lang),
                status="offer_callback",
                offer_callback=True,
            )
        return _finish(answer=t("too_quiet", lang), status="too_quiet")

    # 3. "Thappu" / wrong-topic correction utterance.
    if photo is None and not forced_intent and intent.is_correction_utterance(transcript):
        return _finish(
            answer=t("ask_topic", lang),
            status="ask_correction",
            needs_correction=True,
        )

    # 4. Low confidence read-back (< 0.6) — do NOT act before confirmation.
    if confidence < 0.6 and not confirmed:
        if attempt >= 2:
            return _finish(
                answer=t("callback_offer", lang),
                status="offer_callback",
                offer_callback=True,
            )
        return _finish(
            answer=t("confirm", lang, t=transcript or "..."),
            status="needs_confirmation",
            needs_confirmation=True,
        )

    # 5. Photo upload handling.
    photo_parts = []
    photo_analyzed = False
    combined_text = transcript
    if photo is not None:
        photo_parts.append(t("photo_saved", lang))
        if vision.enabled():
            vision_reply = vision.analyze_photo(photo, transcript, lang)
            if vision_reply and not DOSAGE_RE.search(vision_reply):
                return _finish(
                    answer=f"{t('photo_saved', lang)} {vision_reply}",
                    chosen_intent="disease",
                    intent_source="vision",
                    status="answered",
                    data={"source": "vision", "vision_answer": vision_reply},
                    photo_analyzed=True,
                    demo=False,
                )

    # 6. Intent classification.
    if forced_intent in ("disease", "price", "weather", "reminder"):
        chosen_intent = forced_intent
        intent_source = "forced"
    elif photo is not None and not transcript:
        chosen_intent = "disease"
        intent_source = "photo"
    else:
        cls = intent.classify(combined_text, use_corrections=True)
        if cls["intent"] == "unclear" and photo is not None:
            chosen_intent = "disease"
            intent_source = "photo"
        else:
            chosen_intent = cls["intent"]
            intent_source = cls["source"]

    # 7. Dispatch by intent.
    if chosen_intent == "unclear":
        if attempt >= 2:
            return _finish(
                answer=t("callback_offer", lang),
                chosen_intent="unclear",
                intent_source=intent_source,
                status="offer_callback",
                offer_callback=True,
                photo_analyzed=photo_analyzed,
            )
        if sarvam.enabled():
            ai_reply = sarvam.chat_answer(
                combined_text,
                lang,
                intent_hint="general",
                context=f"Farmer district: {resolved_district}",
            )
            if ai_reply and not DOSAGE_RE.search(ai_reply):
                return _finish(
                    answer=" ".join(photo_parts + [ai_reply]),
                    chosen_intent="unclear",
                    intent_source="sarvam",
                    status="answered",
                    data={"source": "sarvam", "ai_answered": True},
                    photo_analyzed=photo_analyzed,
                    demo=False,
                )
        return _finish(
            answer=t("unclear", lang),
            chosen_intent="unclear",
            intent_source=intent_source,
            status="unclear",
            photo_analyzed=photo_analyzed,
        )

    if chosen_intent == "disease":
        crop = knowledge.detect_crop(combined_text)
        disease, score, hits = knowledge.match_disease(combined_text, crop=crop)
        if disease is None and crop is not None:
            # Try matching symptoms across all crops in case farmer named crop loosely
            disease, score, hits = knowledge.match_disease(combined_text, crop=None)

        label_notice = t("label_line", lang)
        if disease is not None:
            cause = knowledge.localized(disease["cause"], lang)
            remedy = knowledge.localized(disease["remedy"], lang)
            check_next = knowledge.localized(disease["check"], lang)
            data = {
                "disease_id": disease["id"],
                "crop": disease["crop"],
                "crop_local": CROPS.get(disease["crop"], {}).get(lang, disease["crop"]),
                "cause": cause,
                "remedy": remedy,
                "check_next": check_next,
                "label_notice": label_notice,
                "matched_symptoms": hits,
            }
            if sarvam.enabled():
                ctx = f"Crop: {disease['crop']}. Likely cause: {cause}. Remedy: {remedy}. Check next: {check_next}."
                ai_reply = sarvam.chat_answer(combined_text, lang, intent_hint="disease", context=ctx)
                if ai_reply and not DOSAGE_RE.search(ai_reply):
                    if label_notice.split()[0] not in ai_reply:
                        ai_reply = f"{ai_reply} {label_notice}"
                    data["source"] = "sarvam"
                    return _finish(
                        answer=" ".join(photo_parts + [ai_reply]),
                        chosen_intent="disease",
                        intent_source="sarvam",
                        status="answered",
                        data=data,
                        photo_analyzed=photo_analyzed,
                    )
            parts = photo_parts + [
                t("disease_cause", lang, cause=cause),
                remedy,
                check_next,
                label_notice,
                t("closing", lang),
            ]
            return _finish(
                answer=" ".join(parts),
                chosen_intent="disease",
                intent_source=intent_source,
                status="answered",
                data=data,
                photo_analyzed=photo_analyzed,
            )

        if sarvam.enabled() and combined_text:
            ai_reply = sarvam.chat_answer(
                combined_text,
                lang,
                intent_hint="disease",
                context=f"Crop hint: {crop or 'unknown'}",
            )
            if ai_reply and not DOSAGE_RE.search(ai_reply):
                if label_notice.split()[0] not in ai_reply:
                    ai_reply = f"{ai_reply} {label_notice}"
                return _finish(
                    answer=" ".join(photo_parts + [ai_reply]),
                    chosen_intent="disease",
                    intent_source="sarvam",
                    status="answered",
                    data={"crop": crop, "matched_symptoms": [], "source": "sarvam", "label_notice": label_notice},
                    photo_analyzed=photo_analyzed,
                )

        parts = photo_parts + [t("disease_describe", lang)]
        return _finish(
            answer=" ".join(parts),
            chosen_intent="disease",
            intent_source=intent_source,
            status="answered",
            data={"crop": crop, "matched_symptoms": []},
            photo_analyzed=photo_analyzed,
        )

    if chosen_intent == "price":
        demo_districts = mandi.load_demo()
        crop = knowledge.detect_crop(combined_text, include_price_only=True)
        commodity_override = None
        commodity_local = None
        extracted_district = None
        extracted_state = None

        if crop is None and sarvam.enabled():
            entity = sarvam.extract_price_entity(combined_text)
            commodity_override = (entity.get("commodity") or "").strip() or None
            commodity_local = (entity.get("commodity_local") or "").strip() or None
            extracted_district = (entity.get("district") or "").strip() or None
            extracted_state = (entity.get("state") or "").strip() or None

        if crop is None and commodity_override is None:
            if sarvam.enabled():
                ai_reply = sarvam.chat_answer(
                    combined_text,
                    lang,
                    intent_hint="general",
                    context=f"Farmer district: {resolved_district}",
                )
                if ai_reply and not DOSAGE_RE.search(ai_reply):
                    return _finish(
                        answer=" ".join(photo_parts + [ai_reply]),
                        chosen_intent="price",
                        intent_source="sarvam",
                        status="answered",
                        data={"source": "sarvam", "ai_answered": True},
                        photo_analyzed=photo_analyzed,
                        demo=False,
                    )
            crop = demo_districts.get(resolved_district, demo_districts["Coimbatore"])["default_crop"]

        crop_key = crop or commodity_override.lower()
        crop_label = CROPS[crop][lang] if crop in CROPS else (commodity_local or commodity_override)
        target_district = extracted_district or resolved_district
        res = mandi.get_prices(
            target_district,
            crop_key,
            limit=3,
            lang=lang,
            commodity_override=commodity_override,
            state_override=extracted_state,
        )
        if res["mandis"]:
            mandi_list = ", ".join(
                f"{m['mandi_local']} ₹{m['price_per_quintal']}" for m in res["mandis"]
            )
            parts = [t("price", lang, crop=crop_label, list=mandi_list)]
            if res.get("demo"):
                parts.append(t("demo_note", lang))
            parts.append(t("closing", lang))
            return _finish(
                answer=" ".join(parts),
                chosen_intent="price",
                intent_source=intent_source,
                status="answered",
                data=res,
                photo_analyzed=photo_analyzed,
                demo=bool(res.get("demo")),
            )

        district_local = DISTRICT_NAMES.get(target_district, {}).get(lang, target_district)
        if sarvam.enabled():
            ai_reply = sarvam.chat_answer(
                combined_text,
                lang,
                intent_hint="general",
                context=(
                    f"Today's live Agmarknet mandi price for {crop_label} in {target_district} "
                    f"was not reported yet. Politely tell the farmer this and suggest checking the "
                    f"nearest uzhavar sandhai or local mandi office."
                ),
            )
            if ai_reply and not DOSAGE_RE.search(ai_reply):
                return _finish(
                    answer=ai_reply,
                    chosen_intent="price",
                    intent_source="sarvam",
                    status="answered",
                    data=res,
                    photo_analyzed=photo_analyzed,
                    demo=False,
                )
        return _finish(
            answer=f"{t('price_no_data', lang, district=district_local, crop=crop_label)} {t('closing', lang)}",
            chosen_intent="price",
            intent_source=intent_source,
            status="answered",
            data=res,
            photo_analyzed=photo_analyzed,
            demo=False,
        )

    if chosen_intent == "weather":
        res = weather.get_forecast(resolved_district, days=2)
        district_local = DISTRICT_NAMES.get(resolved_district, {}).get(lang, resolved_district)
        parts = [t("weather_intro", lang, district=district_local)]
        has_rain_alert = False
        has_heat_alert = False
        for idx, day in enumerate(res["days"][:2]):
            day_label = DAY_WORDS.get(idx, {}).get(lang, day["date"])
            cond_label = CONDITIONS.get(day["condition"], {}).get(lang, day["condition"])
            parts.append(
                t(
                    "weather_day",
                    lang,
                    label=day_label,
                    cond=cond_label,
                    tmax=day["tmax_c"],
                    rain=day["rain_mm"],
                )
            )
            if "heavy_rain" in day.get("alerts", []):
                has_rain_alert = True
            if "heat" in day.get("alerts", []):
                has_heat_alert = True
        if has_rain_alert:
            parts.append(t("alert_rain", lang))
        if has_heat_alert:
            parts.append(t("alert_heat", lang))
        if res.get("demo"):
            parts.append(t("demo_note", lang))
        parts.append(t("closing", lang))
        return _finish(
            answer=" ".join(parts),
            chosen_intent="weather",
            intent_source=intent_source,
            status="answered",
            data=res,
            photo_analyzed=photo_analyzed,
            demo=bool(res.get("demo")),
        )

    # Reminder intent
    parsed = reminders.parse_reminder(transcript)
    rem = Reminder.objects.create(
        farmer=farmer,
        task=parsed["task"],
        due_at=parsed["due_at"],
        status="pending",
        language=lang,
    )
    date_text, time_text = reminders.format_due(rem.due_at, lang)
    answer = t("reminder_saved", lang, date=date_text, time=time_text, task=rem.task)
    return _finish(
        answer=answer,
        chosen_intent="reminder",
        intent_source=intent_source,
        status="answered",
        data={"reminder": _serialize_reminder(rem, lang)},
        reminder_obj=rem,
        offer_reminder_callback=True,
        photo_analyzed=photo_analyzed,
    )
