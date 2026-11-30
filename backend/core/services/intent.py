"""Keyword-based intent classifier.

Intents: disease, price, weather, reminder, or "unclear". We never guess:
no keyword hit, or a tie between the two best intents, returns "unclear".
Saved farmer corrections are checked first, so a phrase that was corrected
once is routed to the corrected intent from then on.
"""
from .text import jaccard, matched_keywords, normalize

INTENT_KEYWORDS = {
    "disease": {
        "en": ["disease", "spot", "spots", "yellow", "curl", "wilt", "rot", "blight", "fungus",
               "insect", "pest", "worm", "borer", "hole", "holes", "drying", "mold", "mould",
               "mildew", "sick", "dying", "leaf", "leaves", "keeda", "blast", "hopper", "thrips"],
        "ta": ["pulli", "manjal", "noi", "nooi", "vaadal", "vaadi", "poochi", "puchi", "puzhu",
               "azhugal", "karuppu", "surul", "ottai", "ilai", "pugaiyaan",
               "புள்ளி", "மஞ்சள்", "நோய்", "வாடல்", "வாடி", "பூச்சி", "புழு", "அழுகல்", "அழுகி",
               "கருப்பு", "சுருள்", "சுருண்டு", "காய்ந்து", "ஓட்டை", "துளை", "கருகி", "கருகல்",
               "பூஞ்சை", "இலை", "புகையான்", "டிசீஸ்", "ஸ்பாட்", "எல்லோ", "யெல்லோ", "லீப்", "கர்ல்"],
        "mr": ["thipke", "pivla", "pivle", "rog", "kid", "churda",
               "रोग", "ठिपके", "ठिपका", "पिवळे", "पिवळी", "पिवळा", "कीड", "अळी", "सुकले", "सुकत",
               "कुज", "करपा", "बुरशी", "डाग", "पाने", "चुरडा", "तुडतुडे", "फुलकिडे",
               "डिजीज", "स्पॉट", "येलो", "लीफ", "कर्ल"],
        "hi": ["rog", "bimari", "beemari", "daag", "dhabba", "dhabbe", "peela", "peeli", "peele",
               "keede", "kida", "murjha", "illi", "sundi",
               "रोग", "बीमारी", "दाग", "धब्बे", "धब्बा", "पीला", "पीली", "पीले", "कीड़ा", "कीड़े",
               "कीट", "सूख", "मुरझा", "सड़", "झुलसा", "फफूंद", "इल्ली", "सुंडी", "मरोड़", "पत्ते",
               "पत्ती", "फुदका", "छेद", "डिजीज", "डिज़ीज़", "स्पॉट", "येलो", "लीफ", "कर्ल"],
        "bho": ["piyar", "kira", "पियर", "कीरा", "सूखत", "मुरझाइल", "पतई", "सड़ल", "मुरकल"],
    },
    "price": {
        "en": ["price", "prices", "rate", "rates", "mandi", "market", "sell", "selling", "cost",
               "quintal", "rupees", "rupee"],
        "ta": ["vilai", "sandhai", "santhai", "vilaiyil",
               "விலை", "மண்டி", "சந்தை", "மார்க்கெட்", "ரேட்", "குவிண்டால்", "ரூபாய்",
               "பிரைஸ்", "ப்ரைஸ்", "காஸ்ட்"],
        "mr": ["bhav", "bhaav", "dar", "baajar", "bajar",
               "भाव", "दर", "बाजार", "बाजारभाव", "क्विंटल", "प्राइस", "मार्केट", "कॉस्ट"],
        "hi": ["bhav", "bhaav", "daam", "keemat", "kimat", "bazaar", "bazar",
               "भाव", "दाम", "कीमत", "मंडी", "बाजार", "रेट", "क्विंटल", "रुपये", "रुपया", "बेच",
               "प्राइस", "मार्केट", "कॉस्ट"],
        "bho": ["भाव", "दाम", "मंडी", "बजार"],
    },
    "weather": {
        "en": ["weather", "rain", "raining", "forecast", "temperature", "heat", "hot", "wind",
               "storm", "cyclone", "cloud", "humidity"],
        "ta": ["mazhai", "mazha", "veyil", "puyal", "vaanilai", "kulir",
               "மழை", "வானிலை", "வெயில்", "காற்று", "புயல்", "வெப்பம்", "குளிர்", "மேகம்",
               "வெதர்", "ரெயின்", "ஹீட்"],
        "mr": ["paus", "havaman", "vadal",
               "पाऊस", "पावस", "हवामान", "वादळ", "थंडी", "ढग", "वेदर", "रेन", "फॉरकास्ट"],
        "hi": ["barish", "baarish", "mausam", "mosam", "garmi", "aandhi", "toofan", "badal",
               "बारिश", "मौसम", "गर्मी", "आंधी", "तूफान", "ठंड", "बादल", "बरसात", "वर्षा",
               "वेदर", "रेन", "फॉरकास्ट"],
        "bho": ["barkha", "ghaam", "बरखा", "घाम", "बदरी"],
    },
    "reminder": {
        "en": ["remind", "reminder", "remember", "alarm", "don't forget", "dont forget"],
        "ta": ["gnabagam", "gnabaga", "nyabagam", "nyabaga", "ninaivu", "ninaivootu",
               "ஞாபக", "நினைவூட்டு", "நினைவு", "ஞாபகம்", "ரிமைண்டர்", "ரிமைண்ட்", "அலாரம்"],
        "mr": ["athavan", "aathvan", "aathavan", "आठवण", "आठवण करून", "लक्षात", "रिमाइंड", "अलार्म"],
        "hi": ["yaad", "yaad dila", "याद", "रिमाइंडर", "याद दिला", "रिमाइंड", "अलार्म"],
        "bho": ["इयाद", "धियान", "याद"],
    },
}

# Reminder phrases usually also mention a task word ("spray"), so the
# reminder verb counts double.
INTENT_WEIGHTS = {"disease": 1, "price": 1, "weather": 1, "reminder": 2}

CORRECTION_WORDS = ["thappu", "thapu", "தப்பு", "தவறு", "galat", "galt", "गलत", "galti", "गलती",
                    "chuk", "चूक", "चुकीचं", "चुकीचे", "wrong", "not this", "ई ना"]

YES_WORDS = ["ama", "aama", "aamaa", "aamam", "amam", "aam", "ஆமா", "ஆமாம்", "சரி", "sari", "haan",
             "han", "ha", "हाँ", "हां", "हा", "ho", "हो", "hoy", "होय", "ji", "जी", "yes", "ok",
             "okay", "correct", "bilkul", "बिलकुल", "हँ", "ठीक"]
NO_WORDS = ["illa", "illai", "இல்ல", "இல்லை", "nahi", "nahin", "नहीं", "nako", "नको", "nahi",
            "नाही", "na", "ना", "no", "नइखे", "thappu", "தப்பு", "galat", "गलत"]


def all_keywords(intent):
    words = []
    for lang_words in INTENT_KEYWORDS[intent].values():
        words.extend(lang_words)
    return words


def score_intents(text):
    scores = {}
    hits = {}
    for intent in INTENT_KEYWORDS:
        found = matched_keywords(all_keywords(intent), text)
        # Count distinct normalised keywords so "रोग" in hi and mr counts once.
        unique = sorted({normalize(k) for k in found})
        hits[intent] = unique
        scores[intent] = len(unique) * INTENT_WEIGHTS[intent]
    return scores, hits


def find_correction(text):
    """Return the most recent Correction that matches this phrase, if any."""
    from core.models import Correction

    norm = normalize(text)
    if not norm:
        return None
    exact = Correction.objects.filter(normalized_phrase=norm).order_by("-created_at").first()
    if exact:
        return exact
    for corr in Correction.objects.order_by("-created_at")[:500]:
        if jaccard(corr.normalized_phrase, norm) >= 0.6:
            return corr
    return None


def classify(text, use_corrections=True):
    """Classify a transcript.

    Returns dict(intent, scores, hits, source) where source is
    "correction", "keywords", or "none".
    """
    if use_corrections:
        corr = find_correction(text)
        if corr:
            return {"intent": corr.correct_intent, "scores": {}, "hits": {}, "source": "correction",
                    "correction_id": corr.id}

    scores, hits = score_intents(text)
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best, best_score = ranked[0]
    second_score = ranked[1][1]
    if best_score == 0 or best_score == second_score:
        return {"intent": "unclear", "scores": scores, "hits": hits, "source": "none"}
    return {"intent": best, "scores": scores, "hits": hits, "source": "keywords"}


def is_correction_utterance(text):
    """True when the farmer is just saying "that's wrong" (short utterance)."""
    toks = normalize(text).split()
    if not toks or len(toks) > 4:
        return False
    return bool(matched_keywords(CORRECTION_WORDS, text))


def yes_or_no(text):
    norm = normalize(text)
    toks = norm.split()
    if not toks:
        return None
    no = any(normalize(w) in toks for w in NO_WORDS)
    yes = any(normalize(w) in toks for w in YES_WORDS)
    if yes and not no:
        return "yes"
    if no and not yes:
        return "no"
    return None
