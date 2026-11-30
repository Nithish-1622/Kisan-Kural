"""Extract a reminder task and due time from a spoken sentence.

Examples:
  "Naalaikku kaalaila sayaan spray-a gnabagapaduthunga"
      -> task "sayaan spray", tomorrow 07:00
  "kal shaam 5 baje khaad dalna yaad dilana"
      -> task "khaad dalna", tomorrow 17:00
"""
import re
from datetime import datetime, time, timedelta

from django.utils import timezone

from .intent import INTENT_KEYWORDS
from .phrases import DAY_WORDS, PART_OF_DAY, lang_or_default
from .text import normalize

DAY_AFTER = ["naalanniki", "nalanniki", "naalanaikku", "நாளன்னைக்கு", "parso", "parson", "परसों", "parva", "परवा"]
DAY_AFTER_PHRASES = ["நாளை மறுநாள்", "day after tomorrow"]
TOMORROW = ["naalaikku", "naalai", "naalaiku", "nalaiku", "nalaikku", "naalaki", "kal", "kaal", "udya", "udyaa",
            "kalh", "kaalh", "bihan", "tomorrow", "நாளைக்கு", "நாளை", "कल", "उद्या", "काल्ह", "बिहान"]
TODAY = ["inniki", "innaikku", "innaiku", "indru", "inaiku", "aaj", "aaja", "today", "இன்று", "இன்னைக்கு",
         "இன்னிக்கு", "आज"]

PARTS = {
    "morning": (7, ["kaalai", "kaalaila", "kaalaiyila", "kalaila", "kaalayila", "subah", "subha", "sakali",
                    "sakal", "bhore", "bihane", "morning", "காலை", "காலையில", "காலைல", "सुबह", "सकाळी",
                    "सकाळ", "भोरे", "बिहाने"]),
    "afternoon": (13, ["madhiyam", "mathiyam", "dopahar", "dupari", "afternoon", "மதியம்", "दोपहर", "दुपारी",
                       "दुपहरिया"]),
    "evening": (18, ["saayangalam", "saayankaalam", "sayangalam", "maalai", "maalaila", "shaam", "sham",
                     "sandhyakal", "saanjh", "evening", "சாயங்காலம்", "மாலை", "மாலையில", "शाम",
                     "संध्याकाळी", "साँझ", "सांझ"]),
    "night": (20, ["raathiri", "rathiri", "iravu", "raat", "ratri", "night", "இரவு", "ராத்திரி", "रात",
                   "रात्री"]),
}

TIME_SUFFIX = ["am", "pm", "mani", "manikku", "baje", "vajta", "vajata", "oclock", "o'clock", "बजे", "वाजता",
               "மணிக்கு", "மணி"]
FILLER = ["please", "pannunga", "pannu", "panna", "enakku", "ennaku", "mujhe", "mujhko", "mala", "malaa", "ko",
          "ki", "ka", "ke", "la", "me", "karo", "kar", "karna", "karne", "dena", "dilana", "dilaana", "dila",
          "dijiye", "do", "to", "for", "at", "my", "the", "and", "करना", "दिलाना", "दिला", "दिलाइए", "दिलाओ",
          "दिलाईं", "दीजिए", "मुझे", "को", "का", "की", "के", "मला", "करून", "द्या", "दे", "हमके", "हमरा",
          "எனக்கு", "பண்ணுங்க", "பண்ணு", "செய்யுங்க", "kara", "करा", "देना", "दीं", "देब"]

EXPLICIT_COLON = re.compile(r"(\d{1,2})[:.](\d{2})\s*(am|pm)?")
EXPLICIT_SUFFIX = re.compile(r"(\d{1,2})\s*(am|pm|mani|manikku|baje|vajta|vajata|o'?clock|बजे|वाजता|மணிக்கு|மணி)")


def _in(words, toks):
    norm_words = {normalize(w) for w in words}
    return any(t in norm_words for t in toks)


def _prefix_in(words, toks):
    norm_words = [normalize(w) for w in words]
    return any(t.startswith(w) for t in toks for w in norm_words if len(w) > 3)


def _match_day(norm, toks):
    if any(p in norm for p in (normalize(x) for x in DAY_AFTER_PHRASES)) or _in(DAY_AFTER, toks):
        return 2
    if _in(TOMORROW, toks) or _prefix_in(["நாளைக்கு", "naalaikku"], toks):
        return 1
    if _in(TODAY, toks) or _prefix_in(["இன்னைக்கு"], toks):
        return 0
    return None


def _match_part(toks):
    for part, (_hour, words) in PARTS.items():
        if _in(words, toks) or _prefix_in([w for w in words if not w.isascii()], toks):
            return part
    return None


def _explicit_time(raw):
    raw = (raw or "").lower()
    m = EXPLICIT_COLON.search(raw)
    if m:
        return int(m.group(1)), int(m.group(2)), m.group(3)
    m = EXPLICIT_SUFFIX.search(raw)
    if m:
        return int(m.group(1)), 0, m.group(2)
    return None


def parse_reminder(text, now=None):
    now = timezone.localtime(now or timezone.now())
    norm = normalize(text)
    toks = norm.split()

    day_offset = _match_day(norm, toks)
    part = _match_part(toks)
    explicit = _explicit_time(text)

    hour, minute = 8, 0
    if part:
        hour = PARTS[part][0]
    if explicit:
        hour, minute, suffix = explicit
        hour = hour % 24
        minute = min(minute, 59)
        if suffix == "pm" and hour < 12:
            hour += 12
        elif suffix == "am" and hour == 12:
            hour = 0
        elif suffix != "am":
            if part in ("evening", "night") and hour < 12:
                hour += 12
            elif part == "afternoon" and hour < 7:
                hour += 12
            elif part is None and 1 <= hour <= 5:
                hour += 12  # "5 mani" with no other hint: farmers mean evening

    if day_offset is None:
        day_offset = 0 if (part or explicit) else 1
    due_date = now.date() + timedelta(days=day_offset)
    due = timezone.make_aware(datetime.combine(due_date, time(hour, minute)), now.tzinfo)
    if due <= now and day_offset == 0:
        due += timedelta(days=1)

    task = extract_task(toks)
    return {"task": task or text.strip()[:120], "due_at": due, "part_of_day": part,
            "explicit_time": bool(explicit)}


def extract_task(toks):
    skip = set()
    day_words = DAY_AFTER + TOMORROW + TODAY + ["மறுநாள்"]
    skip.update(normalize(w) for w in day_words)
    for _h, words in PARTS.values():
        skip.update(normalize(w) for w in words)
    skip.update(normalize(w) for w in TIME_SUFFIX + FILLER)
    reminder_words = [normalize(w) for ws in INTENT_KEYWORDS["reminder"].values() for w in ws if " " not in w]
    kept = []
    for tok in toks:
        if tok in skip or tok.isdigit() or len(tok) < 2:
            continue
        if any(tok.startswith(r) for r in reminder_words if len(r) >= 3):
            continue
        if any(tok.startswith(normalize(p)) for p in ("நாளைக்கு", "காலையில", "இன்னைக்கு", "மணிக்கு")):
            continue
        kept.append(tok)
    return " ".join(kept)[:120]


def part_of_day_for(hour):
    if 4 <= hour < 12:
        return "morning"
    if 12 <= hour < 16:
        return "afternoon"
    if 16 <= hour < 20:
        return "evening"
    return "night"


def format_due(due, lang, now=None):
    """Return (date_text, time_text) in the farmer's language."""
    lang = lang_or_default(lang)
    now = timezone.localtime(now or timezone.now())
    due = timezone.localtime(due)
    offset = (due.date() - now.date()).days
    date_text = f"{due:%d/%m}"
    if offset in DAY_WORDS:
        date_text = f"{DAY_WORDS[offset][lang]} {date_text}"
    hour12 = due.hour % 12 or 12
    time_text = f"{PART_OF_DAY[part_of_day_for(due.hour)][lang]} {hour12}:{due.minute:02d}"
    return date_text, time_text
