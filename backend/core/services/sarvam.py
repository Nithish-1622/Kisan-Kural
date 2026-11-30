"""Sarvam AI speech-to-text, text-to-speech, and chat answers, called only from the server.

The API key never leaves the backend. Any error or timeout raises
SarvamUnavailable (for speech) or returns None (for chat fallback).
"""
import json
import logging
import re

import requests
from django.conf import settings

from .phrases import SPEECH_CODE, t

logger = logging.getLogger(__name__)

LANG_LABEL = {
    "ta": "Tamil (தமிழ் script)",
    "mr": "Marathi (मराठी Devanagari script)",
    "hi": "Hindi (हिन्दी Devanagari script)",
    "bho": "Bhojpuri (Devanagari script)",
    "en": "English (simple Indian English)",
}


class SarvamUnavailable(Exception):
    pass


def enabled():
    return bool(settings.SARVAM_API_KEY)


def _headers():
    return {"api-subscription-key": settings.SARVAM_API_KEY}


def speech_to_text(audio_file, lang=None):
    """Return dict(transcript, confidence, language_code)."""
    if not enabled():
        raise SarvamUnavailable("SARVAM_API_KEY is blank")
    language_code = SPEECH_CODE.get(lang, "unknown") if lang else "unknown"
    name = getattr(audio_file, "name", "speech.webm") or "speech.webm"
    content_type = getattr(audio_file, "content_type", None) or "audio/webm"
    # Sarvam rejects codec parameters such as "audio/webm;codecs=opus".
    content_type = content_type.split(";")[0]
    try:
        resp = requests.post(
            f"{settings.SARVAM_BASE_URL}/speech-to-text",
            headers=_headers(),
            files={"file": (name, audio_file.read(), content_type)},
            data={"model": settings.SARVAM_STT_MODEL, "language_code": language_code},
            timeout=settings.SARVAM_TIMEOUT,
        )
        resp.raise_for_status()
        body = resp.json()
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Sarvam STT failed: %s", exc)
        raise SarvamUnavailable(str(exc)) from exc
    transcript = (body.get("transcript") or "").strip()
    # Sarvam does not always return a per-utterance confidence. Use the
    # language probability when present; otherwise a neutral 0.8.
    confidence = body.get("confidence")
    if confidence is None:
        confidence = body.get("language_probability")
    if confidence is None:
        confidence = 0.8 if transcript else 0.0
    return {"transcript": transcript, "confidence": float(confidence),
            "language_code": body.get("language_code")}


def text_to_speech(text, lang):
    """Return base64 WAV audio string."""
    if not enabled():
        raise SarvamUnavailable("SARVAM_API_KEY is blank")
    payload = {
        "text": text[:1500],
        "language_code": SPEECH_CODE.get(lang, "hi-IN"),
        "speaker": settings.SARVAM_TTS_SPEAKER,
        "model": settings.SARVAM_TTS_MODEL,
        "pace": 0.95,
    }
    try:
        resp = requests.post(f"{settings.SARVAM_BASE_URL}/text-to-speech", headers=_headers(), json=payload,
                             timeout=settings.SARVAM_TIMEOUT)
        resp.raise_for_status()
        audios = resp.json().get("audios") or []
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Sarvam TTS failed: %s", exc)
        raise SarvamUnavailable(str(exc)) from exc
    if not audios:
        raise SarvamUnavailable("empty TTS response")
    return audios[0]


def speak_payload(text, lang):
    """Audio for a reply, or a flag telling the browser to speak it itself."""
    payload = {"speak_text": text, "speech_language": SPEECH_CODE.get(lang, "hi-IN"),
               "audio_base64": None, "audio_mime": None, "tts_fallback": True}
    if not enabled():
        payload["tts_reason"] = "no_key"
        return payload
    try:
        payload["audio_base64"] = text_to_speech(text, lang)
        payload["audio_mime"] = "audio/wav"
        payload["tts_fallback"] = False
    except SarvamUnavailable:
        payload["tts_reason"] = "error"
    return payload


def _clean_reply(text):
    cleaned = re.sub(r"[*_`#]+", "", str(text or ""))
    cleaned = re.sub(r"^\s*[-•]\s+", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def chat_answer(question, lang, intent_hint="general", context=""):
    """Generate a concise spoken answer in the farmer's language via Sarvam chat completions.

    Returns None when SARVAM_API_KEY is blank or the call fails.
    """
    if not enabled() or not (question or "").strip():
        return None
    target_lang = LANG_LABEL.get(lang, "Hindi (हिन्दी Devanagari script)")
    closing = t("closing", lang)
    extra_rule = ""
    if intent_hint == "disease":
        extra_rule = (
            "Name the likely crop problem, suggest one low-cost local home/organic remedy, "
            "suggest one thing to check next, and tell them to check the pesticide label and "
            "consult the local agriculture officer. NEVER mention any specific chemical or pesticide dosage."
        )
    else:
        extra_rule = "Answer the farmer's exact question clearly and practically. Never give pesticide dosages."

    system_prompt = (
        f"You are Kisan Kural, a helpful voice assistant for smallholder Indian farmers. "
        f"Always reply ONLY in {target_lang}, in simple everyday spoken words for reading aloud. "
        f"Keep the entire reply to 2 to 4 short sentences (under 20 seconds of speech) with NO bullet points, "
        f"NO markdown, and NO headings. {extra_rule} "
        f"End your reply with this short question: {closing}"
    )
    user_msg = question.strip()
    if context:
        user_msg = f"Question: {user_msg}\nReference notes: {context}"

    payload = {
        "model": getattr(settings, "SARVAM_CHAT_MODEL", "sarvam-105b-conversations"),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.5,
        "max_tokens": 220,
    }
    try:
        resp = requests.post(
            f"{settings.SARVAM_BASE_URL}/v1/chat/completions",
            headers=_headers(),
            json=payload,
            timeout=settings.SARVAM_TIMEOUT,
        )
        resp.raise_for_status()
        choices = resp.json().get("choices") or []
        content = choices[0]["message"]["content"] if choices else ""
        cleaned = _clean_reply(content)
        return cleaned or None
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        logger.warning("Sarvam chat failed: %s", exc)
        return None


def extract_price_entity(question):
    """Extract {commodity, commodity_local, district, state} from a mandi price question."""
    if not enabled() or not (question or "").strip():
        return {}
    prompt = (
        "Extract the crop/commodity and Indian location from this farmer's price question. "
        "Reply ONLY with valid JSON with keys: commodity (standard English Agmarknet name like Potato, Banana, "
        "Coconut, Turmeric, Garlic, or empty string if none), commodity_local (crop name in the question's "
        "language, or empty string), district (English city/district name or empty string), state (Indian state "
        "name or empty string)."
    )
    payload = {
        "model": getattr(settings, "SARVAM_CHAT_MODEL", "sarvam-105b-conversations"),
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": question.strip()},
        ],
        "temperature": 0.1,
        "max_tokens": 120,
    }
    try:
        resp = requests.post(
            f"{settings.SARVAM_BASE_URL}/v1/chat/completions",
            headers=_headers(),
            json=payload,
            timeout=settings.SARVAM_TIMEOUT,
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"]
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return {}
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        logger.warning("Sarvam price entity extraction failed: %s", exc)
        return {}
