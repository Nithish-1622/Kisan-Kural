"""Weather: live OpenWeatherMap forecast when WEATHER_API_KEY is set, demo data otherwise."""
import json
import logging
from collections import defaultdict
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import requests
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OWM_URL = "https://api.openweathermap.org/data/2.5/forecast"
HEAVY_RAIN_MM = 64.5
HEAT_C = 40


@lru_cache(maxsize=1)
def load_demo():
    with open(DATA_DIR / "weather_demo.json", encoding="utf-8") as fh:
        return json.load(fh)["districts"]


def add_alerts(day):
    alerts = []
    if day["rain_mm"] >= HEAVY_RAIN_MM or day["condition"] == "heavy_rain":
        alerts.append("heavy_rain")
    if day["tmax_c"] >= HEAT_C:
        alerts.append("heat")
    day["alerts"] = alerts
    return day


def demo_forecast(district, days=2, start=None):
    start = start or timezone.localdate()
    demo_data = load_demo()
    pattern = demo_data.get(district) or demo_data["Coimbatore"]
    out = []
    for i in range(days):
        d = start + timedelta(days=i)
        day = dict(pattern[(d.toordinal()) % len(pattern)])
        day["date"] = d.isoformat()
        out.append(add_alerts(day))
    return out


def _condition(tmax, rain_mm, clouds):
    if rain_mm >= HEAVY_RAIN_MM:
        return "heavy_rain"
    if rain_mm >= 1:
        return "light_rain"
    if tmax >= HEAT_C:
        return "hot"
    if clouds >= 60:
        return "cloudy"
    return "sunny"


def live_forecast(district, days=2):
    params = {"q": f"{district},IN", "appid": settings.WEATHER_API_KEY, "units": "metric"}
    resp = requests.get(OWM_URL, params=params, timeout=settings.EXTERNAL_TIMEOUT)
    resp.raise_for_status()
    buckets = defaultdict(list)
    for item in resp.json().get("list", []):
        d = datetime.fromtimestamp(item["dt"]).date()
        buckets[d].append(item)
    out = []
    for d in sorted(buckets)[:days]:
        items = buckets[d]
        tmax = round(max(i["main"]["temp_max"] for i in items))
        tmin = round(min(i["main"]["temp_min"] for i in items))
        rain = round(sum(i.get("rain", {}).get("3h", 0) for i in items), 1)
        pop = round(max(i.get("pop", 0) for i in items) * 100)
        clouds = sum(i.get("clouds", {}).get("all", 0) for i in items) / len(items)
        out.append(add_alerts({"date": d.isoformat(), "condition": _condition(tmax, rain, clouds),
                               "tmax_c": tmax, "tmin_c": tmin, "rain_mm": rain, "rain_chance": pop}))
    if len(out) < days:
        raise ValueError("incomplete live forecast")
    return out


def get_forecast(district, days=2):
    result = {"district": district, "demo": True, "source": "demo"}
    if settings.WEATHER_API_KEY:
        try:
            result.update({"days": live_forecast(district, days), "demo": False, "source": "openweathermap"})
            return result
        except Exception as exc:
            logger.warning("Live weather failed, using demo data: %s", exc)
            result["live_error"] = True
    result["days"] = demo_forecast(district, days)
    return result
