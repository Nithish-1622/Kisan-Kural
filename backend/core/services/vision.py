"""Multimodal leaf & crop photo analysis.

Uses Sarvam AI's multimodal vision model (gemma4 via /v2/chat/completions) when
SARVAM_API_KEY is set, and falls back to Google Gemini when VISION_API_KEY is
set. When neither key is set (or on any error), returns None so the photo is
stored and the farmer's spoken words are used.
"""
import base64
import logging
import re

import requests
from django.conf import settings

from .phrases import t

logger = logging.getLogger(__name__)
GEMINI_STUDIO_TMPL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GEMINI_VERTEX_TMPL = "https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent"

DESCRIBE_PROMPT = (
    "You are helping an Indian farmer. Look at this crop photo and reply with at most 8 short English "
    "symptom words separated by commas (for example: yellow, spots, curl, holes, wilt, rot, purple, "
    "healthy). Reply with only the words."
)

LANG_LABEL = {
    "ta": "Tamil (தமிழ் script)",
    "mr": "Marathi (मराठी Devanagari script)",
    "hi": "Hindi (हिन्दी Devanagari script)",
    "bho": "Bhojpuri (Devanagari script)",
    "en": "English (simple Indian English)",
}


def enabled():
    return bool(settings.SARVAM_API_KEY or settings.VISION_API_KEY)


def _detect_mime(django_file):
    mime = getattr(django_file, "content_type", None)
    if mime and mime.startswith("image/"):
        return mime.split(";")[0]
    name = (getattr(django_file, "name", "") or "").lower()
    if name.endswith(".png"):
        return "image/png"
    if name.endswith(".webp"):
        return "image/webp"
    return "image/jpeg"


def _read_image_b64(django_file):
    django_file.seek(0)
    data = base64.b64encode(django_file.read()).decode("ascii")
    mime = _detect_mime(django_file)
    django_file.seek(0)
    return data, mime


def _clean(text):
    cleaned = re.sub(r"[*_`#]+", "", str(text or ""))
    cleaned = re.sub(r"^\s*[-•]\s+", "", cleaned, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", cleaned).strip()


def _call_sarvam_vision(b64, mime, prompt, max_tokens=220):
    if not settings.SARVAM_API_KEY:
        return None
    payload = {
        "model": getattr(settings, "SARVAM_VISION_MODEL", "gemma4"),
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                ],
            }
        ],
        "temperature": 0.3,
        "max_tokens": max_tokens,
    }
    try:
        resp = requests.post(
            f"{settings.SARVAM_BASE_URL}/v2/chat/completions",
            headers={"api-subscription-key": settings.SARVAM_API_KEY},
            json=payload,
            timeout=max(float(settings.SARVAM_TIMEOUT), 20.0),
        )
        resp.raise_for_status()
        choices = resp.json().get("choices") or []
        content = choices[0]["message"]["content"] if choices else ""
        return _clean(content) or None
    except requests.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        logger.warning("Sarvam vision failed with HTTP %s", code)
        return None
    except Exception as exc:
        logger.warning("Sarvam vision failed: %s", type(exc).__name__)
        return None


def _call_gemini_vision(b64, mime, prompt):
    if not settings.VISION_API_KEY:
        return None
    key = settings.VISION_API_KEY
    model = getattr(settings, "VISION_MODEL", "gemini-2.0-flash")
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": b64}}]}]}
    try:
        if key.startswith("AQ."):
            url = GEMINI_VERTEX_TMPL.format(model=model)
            resp = requests.post(url, params={"key": key}, json=body, timeout=settings.EXTERNAL_TIMEOUT)
        else:
            url = GEMINI_STUDIO_TMPL.format(model=model)
            resp = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=settings.EXTERNAL_TIMEOUT)
        resp.raise_for_status()
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        return _clean(text) or None
    except requests.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        logger.warning("Gemini vision failed with HTTP %s", code)
        return None
    except Exception as exc:
        logger.warning("Gemini vision failed: %s", type(exc).__name__)
        return None


def analyze_photo(django_file, question="", lang="ta"):
    """Look at the crop/leaf photo and answer the farmer's exact question in their language."""
    if not enabled() or django_file is None:
        return None
    try:
        b64, mime = _read_image_b64(django_file)
    except Exception:
        return None

    target_lang = LANG_LABEL.get(lang, "Hindi (हिन्दी Devanagari script)")
    closing = t("closing", lang)
    user_q = (question or "").strip() or "Identify this leaf or crop and say if it looks healthy or diseased."
    prompt = (
        f"You are Kisan Kural, a helpful voice assistant for Indian farmers. Look closely at this photo and "
        f"answer the farmer's question directly: \"{user_q}\". "
        f"Reply ONLY in {target_lang}, in 2 to 4 short, plain spoken sentences with NO markdown or bullet points. "
        f"Be strictly honest about what is visible: if the leaf looks healthy and green, identify the plant/leaf "
        f"and say clearly that it looks healthy — do NOT invent yellow spots or diseases that are not in the photo. "
        f"Only if visible disease or pest damage is actually present in the image: name the likely problem, "
        f"give one low-cost local remedy, one thing to check next, and remind them to check the pesticide label "
        f"and consult the local agriculture officer (NEVER give any pesticide dosage). "
        f"End with this short question: {closing}"
    )

    reply = _call_sarvam_vision(b64, mime, prompt, max_tokens=220)
    if reply:
        return reply
    return _call_gemini_vision(b64, mime, prompt)


def describe_photo(django_file):
    if not enabled() or django_file is None:
        return None
    try:
        b64, mime = _read_image_b64(django_file)
    except Exception:
        return None
    reply = _call_sarvam_vision(b64, mime, DESCRIBE_PROMPT, max_tokens=60)
    if reply:
        return reply[:200]
    reply = _call_gemini_vision(b64, mime, DESCRIBE_PROMPT)
    return reply[:200] if reply else None
