"""Safety triggers: serious crop loss, health risk, pesticide poisoning symptoms."""
from .text import matched_keywords

SAFETY_KEYWORDS = {
    "poisoning": [
        # English
        "poison", "poisoning", "vomit", "vomiting", "dizzy", "dizziness", "faint", "unconscious",
        "breathing problem", "can't breathe", "cannot breathe", "swallowed", "drank pesticide", "fits",
        # Tamil
        "visham", "vaanthi", "mayakkam", "mayangi", "moochu", "விஷம்", "வாந்தி", "மயக்கம்", "மயங்கி",
        "மூச்சு", "தலைசுற்றல்", "தலை சுத்து",
        # Hindi / Bhojpuri
        "zahar", "jahar", "ulti", "chakkar", "behosh", "saans", "ज़हर", "जहर", "उल्टी",
        "चक्कर", "बेहोश", "साँस", "सांस", "माहुर",
        # Marathi
        "vishbadha", "vishbadha", "ओकारी", "उलटी", "विषबाधा", "शुद्ध हरपली", "श्वास", "भोवळ",
    ],
    "crop_loss": [
        "crop loss", "total loss", "whole crop", "entire crop", "all plants dead", "everything destroyed",
        "mothama", "motham poch", "ellam poch", "முழுசா", "எல்லாம் போச்சு", "மொத்தமா", "முழு பயிரும்",
        "पूरी फसल", "सारी फसल", "फसल बर्बाद", "बर्बाद", "सब खत्म", "नष्ट", "barbaad", "barbad", "sab khatam",
        "पूर्ण पीक", "सगळं पीक", "पीक गेलं", "सब फसल", "सगरो फसल", "चौपट",
    ],
}


def check_safety(text):
    """Return dict(alert, reasons, matched) for a transcript."""
    reasons, matched = [], []
    for reason, words in SAFETY_KEYWORDS.items():
        hits = matched_keywords(words, text)
        if hits:
            reasons.append(reason)
            matched.extend(hits)
    return {"alert": bool(reasons), "reasons": reasons, "matched": matched}
