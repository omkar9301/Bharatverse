"""
BharatVerse — app/services/data_service.py
All data retrieval helpers used by route handlers.
"""


def get_all_states(ml) -> list:
    return [
        {
            "id":          s["id"],
            "name":        s["name"],
            "capital":     s["capital"],
            "region":      s["region"],
            "coordinates": s.get("coordinates", {}),
            "cultural_tags": s.get("cultural_tags", [])[:4],
            "interest_tags": s.get("interest_tags", []),
            "known_for":   s.get("known_for", [])[:3],
            "best_time_to_visit": s.get("best_time_to_visit", ""),
            "climate":     s.get("climate", ""),
            "popularity_score": s.get("popularity_score", 0),
        }
        for s in ml.states_data.values()
    ]


def get_state_detail(state_id: str, ml) -> dict | None:
    state = ml.states_data.get(state_id)
    if not state:
        return None

    # Enrich with related content
    festivals = [f for f in ml.festivals_data.values() if f.get("state_id") == state_id]
    foods     = [f for f in ml.foods_data.values()     if f.get("state_id") == state_id]
    monuments = [m for m in ml.monuments_data.values() if m.get("state_id") == state_id]
    tourist   = [t for t in ml.tourist_data.values()   if t.get("state_id") == state_id]

    return {
        **state,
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
    return ml.foods_data.get(food_id)


def get_monument_detail(monument_id: str, ml) -> dict | None:
    return ml.monuments_data.get(monument_id)


def get_festival_detail(festival_id: str, ml) -> dict | None:
    return ml.festivals_data.get(festival_id)


def get_tourist_detail(place_id: str, ml) -> dict | None:
    return ml.tourist_data.get(place_id)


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
                "region": s["region"], "coordinates": s.get("coordinates",{})}

    def slim_food(f):
        return {"id": f["id"], "name": f["name"], "state_id": f.get("state_id",""),
                "type": f.get("type",""), "spice_level": f.get("spice_level",""),
                "is_vegetarian": f.get("is_vegetarian", True)}

    def slim_monument(m):
        return {"id": m["id"], "name": m["name"], "city": m.get("city",""),
                "state_id": m.get("state_id",""), "type": m.get("type",""),
                "unesco": m.get("unesco", False)}

    def slim_festival(f):
        return {"id": f["id"], "name": f["name"], "state_id": f.get("state_id",""),
                "month": f.get("month",""), "type": f.get("type","")}

    def slim_tourist(t):
        return {"id": t["id"], "name": t["name"], "state_id": t.get("state_id",""),
                "type": t.get("type",""), "best_time_to_visit": t.get("best_time_to_visit","")}

    return {
        "query":         query,
        "total":         len(states)+len(foods)+len(monuments)+len(festivals)+len(tourist),
        "states":        [slim_state(s)    for s in states[:limit]],
        "foods":         [slim_food(f)     for f in foods[:limit]],
        "monuments":     [slim_monument(m) for m in monuments[:limit]],
        "festivals":     [slim_festival(f) for f in festivals[:limit]],
        "tourist_places":[slim_tourist(t)  for t in tourist[:limit]],
    }


def get_reviews_for_entity(entity_id: str, entity_type: str) -> list:
    """
    Placeholder — in a real deployment this reads from MongoDB.
    Returns empty list for now; replaced by actual DB reads in Phase 5.
    """
    return []
