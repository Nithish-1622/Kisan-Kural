"""Text helpers shared by the intent classifier, disease matcher and parsers.

Farmers mix scripts and English ("thakkali rate", "टमाटर का bhav"), so all
matching works on a normalised, lower-cased token list. Single-word keywords
match as *prefixes* of a token, which handles Tamil and Marathi suffixes
("மழையா", "விலைக்கு", "पावसाचा"). Multi-word keywords match as substrings
of the normalised text.
"""
import re
import unicodedata

NUKTA = "\u093c"
TOKEN_RE = re.compile(r"[0-9a-z\u0900-\u097f\u0b80-\u0bff']+")


def normalize(text):
    if not text:
        return ""
    text = unicodedata.normalize("NFD", str(text).lower())
    text = text.replace(NUKTA, "")
    text = unicodedata.normalize("NFC", text)
    # Treat hyphen/underscore as spaces: "spray-a" -> "spray a"
    tokens = TOKEN_RE.findall(text.replace("-", " ").replace("_", " "))
    return " ".join(tokens)


def tokens(text):
    return normalize(text).split()


def keyword_matches(keyword, norm_text, token_list):
    kw = normalize(keyword)
    if not kw:
        return False
    if " " in kw:
        return kw in norm_text
    return any(tok.startswith(kw) for tok in token_list)


def matched_keywords(keywords, text):
    norm = normalize(text)
    toks = norm.split()
    return [k for k in keywords if keyword_matches(k, norm, toks)]


def jaccard(a, b):
    sa, sb = set(tokens(a)), set(tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def estimate_speech_seconds(text):
    """Rough estimate for Indic TTS: about 14 characters per second."""
    return len(text or "") / 14.0
