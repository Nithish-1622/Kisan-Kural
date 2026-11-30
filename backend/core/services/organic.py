"""Organic farming recipes and companion crop planner loader."""
import json
from functools import lru_cache
from pathlib import Path

from .phrases import lang_or_default

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_organic_guide():
    with open(DATA_DIR / "organic_guide.json", encoding="utf-8") as fh:
        return json.load(fh)


def _pick(field_map, lang):
    if not isinstance(field_map, dict):
        return field_map
    return (
        field_map.get(lang)
        or field_map.get("en")
        or field_map.get("hi")
        or next(iter(field_map.values()), "")
    )


def get_organic_guide(lang="ta", category=None):
    lang = lang_or_default(lang)
    raw = load_organic_guide()
    cat = (category or "").strip().lower()

    recipes = []
    for item in raw.get("recipes", []):
        if cat and cat != "all" and item.get("category") != cat:
            continue
        recipes.append({
            "id": item["id"],
            "category": item["category"],
            "title": _pick(item["title"], lang),
            "best_for": _pick(item["best_for"], lang),
            "ingredients": _pick(item["ingredients"], lang),
            "steps": _pick(item["steps"], lang),
            "ask_prompt": _pick(item["ask_prompt"], lang),
        })

    companions = []
    for item in raw.get("companions", []):
        companions.append({
            "crop": item["crop"],
            "crop_name": _pick(item["crop_name"], lang),
            "companion_crop": _pick(item["companion_crop"], lang),
            "organic_manure": _pick(item["organic_manure"], lang),
            "watering_tip": _pick(item["watering_tip"], lang),
            "natural_defense": _pick(item["natural_defense"], lang),
        })

    return {
        "language": lang,
        "recipes": recipes,
        "companions": companions,
    }
