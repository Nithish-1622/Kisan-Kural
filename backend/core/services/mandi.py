"""Mandi prices: live data.gov.in (Agmarknet) when MANDI_API_KEY is set, demo data otherwise."""
import json
import logging
import math
import time
from functools import lru_cache
from pathlib import Path

import requests
from django.conf import settings
from django.utils import timezone

from .phrases import EXTRA_DISTRICTS

logger = logging.getLogger(__name__)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CROPS = ("tomato", "onion", "brinjal", "chilli", "paddy")
AGMARK_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
AGMARK_COMMODITY = {
    "tomato": "Tomato",
    "onion": "Onion",
    "brinjal": "Brinjal",
    "chilli": "Green Chilli",
    "paddy": "Paddy(Dhan)(Common)",
    "potato": "Potato",
    "banana": "Banana",
    "carrot": "Carrot",
    "cabbage": "Cabbage",
    "cauliflower": "Cauliflower",
    "beans": "Beans",
    "okra": "Bhindi(Ladies Finger)",
    "garlic": "Garlic",
    "ginger": "Ginger(Green)",
    "turmeric": "Turmeric",
    "coconut": "Coconut",
    "cotton": "Cotton",
    "wheat": "Wheat",
    "maize": "Maize",
    "groundnut": "Groundnut",
    "drumstick": "Drumstick",
    "beetroot": "Beetroot",
    "lemon": "Lemon",
    "mango": "Mango",
    "cucumber": "Cucumbar(Kheera)",
    "radish": "Raddish",
    "coriander": "Coriander(Leaves)",
    "pumpkin": "Pumpkin",
    "bitter_gourd": "Bitter gourd",
    "bottle_gourd": "Bottle gourd",
    "sugarcane": "Sugarcane",
}

AGMARK_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KisanKural/1.0",
    "Accept": "application/json",
}

_LIVE_CACHE = {}
_CACHE_TTL_SECONDS = 900


@lru_cache(maxsize=1)
def load_demo():
    with open(DATA_DIR / "mandi_demo.json", encoding="utf-8") as fh:
        return json.load(fh)["districts"]


def districts():
    return list(load_demo().keys())


def resolve_district(name):
    if not name:
        return None
    target = str(name).strip().lower()
    for d in load_demo():
        if d.lower() == target:
            return d
    for d in EXTRA_DISTRICTS:
        if d.lower() == target:
            return d
    return None


def state_for_district(district):
    demo = load_demo()
    if district in demo:
        return demo[district]["state"]
    if district in EXTRA_DISTRICTS:
        return EXTRA_DISTRICTS[district]["state"]
    return None


def _daily_factor(seed, day):
    return 1 + 0.06 * math.sin(day.toordinal() * 0.9 + seed)


def _round10(value):
    return int(round(value / 10.0) * 10)


def mandi_display_name(mandi, lang):
    key = {"ta": "name_ta", "mr": "name_mr", "hi": "name_hi", "bho": "name_hi"}.get(lang)
    return mandi.get(key) or mandi["name"]


def demo_prices(district, crop, day=None, lang=None):
    day = day or timezone.localdate()
    info = load_demo()[district]
    base = info["base"][crop]
    rows = []
    for i, m in enumerate(sorted(info["mandis"], key=lambda m: m["distance_km"])):
        price = _round10(base * m["factor"] * _daily_factor(i + len(crop), day))
        rows.append({
            "mandi": m["name"],
            "mandi_local": mandi_display_name(m, lang) if lang else m["name"],
            "district": district,
            "distance_km": m["distance_km"],
            "crop": crop,
            "price_per_quintal": price,
            "min_price": _round10(price * 0.9),
            "max_price": _round10(price * 1.08),
        })
    return rows


def _fetch_agmark(params):
    resp = requests.get(
        AGMARK_URL,
        params=params,
        headers=AGMARK_HEADERS,
        timeout=settings.EXTERNAL_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get("records", [])


def live_prices(district, crop, commodity_override=None, state_override=None):
    commodity = commodity_override or AGMARK_COMMODITY.get(crop) or str(crop).title()
    state = state_override or state_for_district(district)
    cache_key = (district, state or "", commodity)
    cached = _LIVE_CACHE.get(cache_key)
    if cached and (time.monotonic() - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    base_params = {
        "api-key": settings.MANDI_API_KEY,
        "format": "json",
        "limit": 20,
        "filters[commodity]": commodity,
    }
    records = []
    if state and district:
        records = _fetch_agmark({**base_params, "filters[state]": state, "filters[district]": district})
    if not records and state:
        records = _fetch_agmark({**base_params, "filters[state]": state})
    if not records:
        records = _fetch_agmark({**base_params, "limit": 10})

    rows = []
    for r in records:
        try:
            price = int(float(r.get("modal_price")))
        except (TypeError, ValueError):
            continue
        rows.append({
            "mandi": r.get("market", ""),
            "mandi_local": r.get("market", ""),
            "district": r.get("district") or district,
            "distance_km": None,
            "crop": crop,
            "price_per_quintal": price,
            "min_price": int(float(r.get("min_price") or price)),
            "max_price": int(float(r.get("max_price") or price)),
            "arrival_date": r.get("arrival_date"),
        })
    if not rows:
        raise ValueError(f"no live mandi records for {commodity}")
    _LIVE_CACHE[cache_key] = (time.monotonic(), rows)
    return rows


def get_prices(district, crop, limit=3, lang=None, commodity_override=None, state_override=None):
    """Return nearest `limit` mandis. Only uses demo data for known demo crops & districts."""
    result = {
        "district": district,
        "crop": crop,
        "date": timezone.localdate().isoformat(),
        "unit": "quintal",
        "demo": False,
        "source": "none",
        "mandis": [],
    }
    if settings.MANDI_API_KEY:
        try:
            rows = live_prices(
                district,
                crop,
                commodity_override=commodity_override,
                state_override=state_override,
            )
            result.update({"mandis": rows[:limit], "demo": False, "source": "data.gov.in"})
            return result
        except Exception as exc:
            logger.warning("Live mandi prices failed for %s/%s: %s", district, commodity_override or crop, exc)
            result["live_error"] = True

    if not commodity_override and crop in CROPS and district in load_demo():
        result["demo"] = True
        result["source"] = "demo"
        result["mandis"] = demo_prices(district, crop, lang=lang)[:limit]
        return result

    result["no_live_data"] = True
    return result
