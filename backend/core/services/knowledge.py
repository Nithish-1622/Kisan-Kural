"""Crop disease knowledge base lookup."""
import json
from functools import lru_cache
from pathlib import Path

from .phrases import CROP_KEYWORDS, PRICE_ONLY_CROP_KEYWORDS, lang_or_default
from .text import matched_keywords, normalize

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_diseases():
    with open(DATA_DIR / "diseases.json", encoding="utf-8") as fh:
        return json.load(fh)["diseases"]


def detect_crop(text, include_price_only=False):
    for crop, words in CROP_KEYWORDS.items():
        if matched_keywords(words, text):
            return crop
    if include_price_only:
        for crop, words in PRICE_ONLY_CROP_KEYWORDS.items():
            if matched_keywords(words, text):
                return crop
    return None


def match_disease(text, crop=None):
    """Return (disease, score, matched_keywords). disease is None if no symptom matched."""
    crop = crop or detect_crop(text)
    best, best_score, best_hits = None, 0, []
    for disease in load_diseases():
        if crop and disease["crop"] != crop:
            continue
        words = [w for lang_words in disease["symptoms"].values() for w in lang_words]
        hits = sorted({normalize(w) for w in matched_keywords(words, text)})
        score = len(hits)
        if score > best_score:
            best, best_score, best_hits = disease, score, hits
    return best, best_score, best_hits


def localized(entry_field, lang):
    lang = lang_or_default(lang)
    return entry_field.get(lang) or entry_field.get("en", "")
