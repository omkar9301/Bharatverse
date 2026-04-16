"""
BharatVerse — app/services/data_service.py
All data retrieval helpers used by route handlers.
Images are injected from data/raw/image_map.json; the file is re-read
whenever it changes on disk so edits take effect without restarting Flask.
"""

import os
import json

_IMAGE_MAP_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data", "raw", "image_map.json"
)
_IMAGE_MAP: dict = {}
_IMAGE_MAP_MTIME: float = 0.0


def _get_image_map() -> dict:
    """Return the image map, reloading from disk if the file has changed."""
    global _IMAGE_MAP, _IMAGE_MAP_MTIME
    try:
        mtime = os.path.getmtime(_IMAGE_MAP_PATH)
        if mtime != _IMAGE_MAP_MTIME:
            with open(_IMAGE_MAP_PATH, "r", encoding="utf-8") as f:
                _IMAGE_MAP = json.load(f)
            _IMAGE_MAP_MTIME = mtime
    except Exception:
        pass
    return _IMAGE_MAP


def _img(entity_type: str, entity_id: str) -> str:
    """Return a proxied image URL for an entity, or empty string if not found."""
    import urllib.parse
    raw = _get_image_map().get(entity_type, {}).get(entity_id, "")
    if not raw:
        return ""
    return "/api/img?url=" + urllib.parse.quote(raw, safe="")


def get_all_states(ml) -> list:
    return [
        {
            "id":           s["id"],
            "name":         s["name"],
            "capital":      s["capital"],
            "region":       s["region"],
            "coordinates":  s.get("coordinates", {}),
            "cultural_tags":s.get("cultural_tags", [])[:4],
            "interest_tags":s.get("interest_tags", []),
            "known_for":    s.get("known_for", [])[:3],
            "best_time_to_visit": s.get("best_time_to_visit", ""),
            "climate":      s.get("climate", ""),
            "popularity_score": s.get("popularity_score", 0),
            "image_url":    _img("states", s["id"]),
        }
        for s in ml.states_data.values()
    ]


def get_state_detail(state_id: str, ml) -> dict | None:
    state = ml.states_data.get(state_id)
    if not state:
        return None

    festivals = [f for f in ml.festivals_data.values() if f.get("state_id") == state_id]
    foods     = [f for f in ml.foods_data.values()     if f.get("state_id") == state_id]
    monuments = [m for m in ml.monuments_data.values() if m.get("state_id") == state_id]
    tourist   = [t for t in ml.tourist_data.values()   if t.get("state_id") == state_id]

    # Inject image URLs into related items
    for f in festivals:
        f.setdefault("image_url", _img("festivals", f["id"]))
    for f in foods:
        f.setdefault("image_url", _img("foods", f["id"]))
    for m in monuments:
        m.setdefault("image_url", _img("monuments", m["id"]))
    for t in tourist:
        t.setdefault("image_url", _img("tourist_places", t["id"]))

    return {
        **state,
        "image_url": _img("states", state_id),
        "categories": {
            "festivals":      festivals,
            "foods":          foods,
            "monuments":      monuments,
            "tourist_places": tourist,
        },
        "category_counts": {
            "festivals":      len(festivals),
            "foods":          len(foods),
            "monuments":      len(monuments),
            "tourist_places": len(tourist),
        }
    }


def get_food_detail(food_id: str, ml) -> dict | None:
    food = ml.foods_data.get(food_id)
    if not food:
        return None
    return {**food, "image_url": _img("foods", food_id)}


def get_monument_detail(monument_id: str, ml) -> dict | None:
    mon = ml.monuments_data.get(monument_id)
    if not mon:
        return None

    # VR media: proxy each photo URL, keep youtube ID as-is
    raw_vr = _get_image_map().get("vr_media", {}).get(monument_id, {})
    import urllib.parse
    vr_photos = [
        "/api/img?url=" + urllib.parse.quote(p, safe="")
        for p in raw_vr.get("photos", [])
        if p
    ]
    vr_youtube = raw_vr.get("youtube", "")

    return {
        **mon,
        "image_url":  _img("monuments", monument_id),
        "vr_photos":  vr_photos,
        "vr_youtube": vr_youtube,
    }


def get_festival_detail(festival_id: str, ml) -> dict | None:
    f = ml.festivals_data.get(festival_id)
    if not f:
        return None
    return {**f, "image_url": _img("festivals", festival_id)}


def get_tourist_detail(place_id: str, ml) -> dict | None:
    t = ml.tourist_data.get(place_id)
    if not t:
        return None
    return {**t, "image_url": _img("tourist_places", place_id)}


def search(query: str, ml, limit: int = 20) -> dict:
    """Full-text search across all entity types."""
    q = query.lower().strip()
    if len(q) < 2:
        return {"states": [], "foods": [], "monuments": [], "festivals": [], "tourist_places": []}

    def _match(item: dict, fields: list) -> bool:
        for field in fields:
            val = item.get(field, "")
            if isinstance(val, list):
                if any(q in str(v).lower() for v in val):
                    return True
            elif q in str(val).lower():
                return True
        return False

    states    = [s for s in ml.states_data.values()
                 if _match(s, ["name","capital","region","cultural_tags","known_for","description"])]
    foods     = [f for f in ml.foods_data.values()
                 if _match(f, ["name","state_id","type","description","tags","ingredients"])]
    monuments = [m for m in ml.monuments_data.values()
                 if _match(m, ["name","city","state_id","type","dynasty","description","tags"])]
    festivals = [f for f in ml.festivals_data.values()
                 if _match(f, ["name","state_id","type","significance","tags"])]
    tourist   = [t for t in ml.tourist_data.values()
                 if _match(t, ["name","state_id","type","description","tags"])]

    def slim_state(s):
        return {"id": s["id"], "name": s["name"], "capital": s["capital"],
                "region": s["region"], "coordinates": s.get("coordinates",{}),
                "image_url": _img("states", s["id"])}

    def slim_food(f):
        return {"id": f["id"], "name": f["name"], "state_id": f.get("state_id",""),
                "type": f.get("type",""), "spice_level": f.get("spice_level",""),
                "is_vegetarian": f.get("is_vegetarian", True),
                "image_url": _img("foods", f["id"])}

    def slim_monument(m):
        return {"id": m["id"], "name": m["name"], "city": m.get("city",""),
                "state_id": m.get("state_id",""), "type": m.get("type",""),
                "unesco": m.get("unesco", False),
                "image_url": _img("monuments", m["id"])}

    def slim_festival(f):
        return {"id": f["id"], "name": f["name"], "state_id": f.get("state_id",""),
                "month": f.get("month",""), "type": f.get("type",""),
                "image_url": _img("festivals", f["id"])}

    def slim_tourist(t):
        return {"id": t["id"], "name": t["name"], "state_id": t.get("state_id",""),
                "type": t.get("type",""), "best_time_to_visit": t.get("best_time_to_visit",""),
                "image_url": _img("tourist_places", t["id"])}

    return {
        "query":          query,
        "total":          len(states)+len(foods)+len(monuments)+len(festivals)+len(tourist),
        "states":         [slim_state(s)    for s in states[:limit]],
        "foods":          [slim_food(f)     for f in foods[:limit]],
        "monuments":      [slim_monument(m) for m in monuments[:limit]],
        "festivals":      [slim_festival(f) for f in festivals[:limit]],
        "tourist_places": [slim_tourist(t)  for t in tourist[:limit]],
    }


def get_reviews_for_entity(entity_id: str, entity_type: str) -> list:
    return []
