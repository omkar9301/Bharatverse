"""
BharatVerse — app/services/recommendation_service.py
All recommendation logic: similar states, foods, monuments,
interest-based rankings, and cross-entity suggestions.
"""

import numpy as np


def _get_similar(entity_id: str, cosine_matrix, item_index: dict,
                 raw_data: dict, top_n: int = 4) -> list:
    """Generic cosine-similarity lookup for any entity type."""
    if cosine_matrix is None or item_index is None:
        return []
    if entity_id not in item_index:
        return []

    row_idx = item_index[entity_id]
    scores  = list(enumerate(cosine_matrix[row_idx]))
    scores  = sorted(scores, key=lambda x: x[1], reverse=True)

    # Invert index: row → id
    idx_to_id = {v: k for k, v in item_index.items()}

    results = []
    for i, score in scores:
        if i == row_idx:
            continue
        item_id = idx_to_id.get(i)
        if item_id and item_id in raw_data:
            item = raw_data[item_id]
            results.append({
                "id":         item_id,
                "name":       item.get("name", item_id),
                "similarity": round(float(score), 4),
                "state_id":   item.get("state_id", item.get("id", "")),
            })
        if len(results) >= top_n:
            break

    return results


# ── Public API ────────────────────────────────────────────────────────────────

def similar_states(state_id: str, ml, top_n: int = 4) -> list:
    """Return states similar to the given state."""
    idx = ml.item_index.get("states", {}) if ml.item_index else {}
    return _get_similar(state_id, ml.cosine_states, idx, ml.states_data, top_n)


def similar_foods(food_id: str, ml, top_n: int = 4) -> list:
    idx = ml.item_index.get("foods", {}) if ml.item_index else {}
    return _get_similar(food_id, ml.cosine_foods, idx, ml.foods_data, top_n)


def similar_monuments(monument_id: str, ml, top_n: int = 4) -> list:
    idx = ml.item_index.get("monuments", {}) if ml.item_index else {}
    return _get_similar(monument_id, ml.cosine_monuments, idx, ml.monuments_data, top_n)


def similar_tourist_places(place_id: str, ml, top_n: int = 4) -> list:
    idx = ml.item_index.get("tourist_places", {}) if ml.item_index else {}
    return _get_similar(place_id, ml.cosine_tourist, idx, ml.tourist_data, top_n)


def by_interest(interest: str, ml, top_n: int = 6) -> dict:
    """
    Return top states/foods/monuments for a given interest tag.
    interest: "heritage" | "foodie" | "adventure" | "spiritual" | "nature"
    """
    if not ml.interest_map or interest not in ml.interest_map:
        return {"states": [], "foods": [], "monuments": []}

    data = ml.interest_map[interest]

    def enrich_list(id_name_list, raw_data):
        out = []
        for item_id, name in id_name_list[:top_n]:
            item = raw_data.get(item_id, {})
            out.append({
                "id":          item_id,
                "name":        name,
                "description": item.get("description", "")[:150] + "...",
                "tags":        item.get("cultural_tags", item.get("tags", [])),
            })
        return out

    return {
        "interest":  interest,
        "states":    enrich_list(data.get("states",    []), ml.states_data),
        "foods":     enrich_list(data.get("foods",     []), ml.foods_data),
        "monuments": enrich_list(data.get("monuments", []), ml.monuments_data),
    }


def for_state(state_id: str, ml) -> dict:
    """
    Cross-entity recommendations for a state:
    similar states + top foods + top monuments in that state.
    """
    cross     = ml.cross_entity_map or {}
    food_ids  = cross.get("state_to_foods",     {}).get(state_id, [])[:4]
    mon_ids   = cross.get("state_to_monuments", {}).get(state_id, [])[:4]

    foods     = [ml.foods_data[fid]     for fid in food_ids     if fid in ml.foods_data]
    monuments = [ml.monuments_data[mid] for mid in mon_ids       if mid in ml.monuments_data]

    def slim(items, keep=("id","name","type","popularity_score")):
        return [{k: v for k, v in item.items() if k in keep} for item in items]

    return {
        "similar_states": similar_states(state_id, ml, top_n=3),
        "top_foods":      slim(foods),
        "top_monuments":  slim(monuments),
    }


def trending(ml, top_n: int = 8) -> list:
    """Return top-N states sorted by popularity score."""
    states = list(ml.states_data.values())
    states_sorted = sorted(states, key=lambda s: s.get("popularity_score", 0), reverse=True)
    return [
        {
            "id":          s["id"],
            "name":        s["name"],
            "region":      s["region"],
            "known_for":   s.get("known_for", [])[:3],
            "coordinates": s.get("coordinates", {}),
            "tags":        s.get("cultural_tags", [])[:4],
        }
        for s in states_sorted[:top_n]
    ]


def personalized(user_interests: list, viewed_states: list, ml, top_n: int = 5) -> list:
    """
    Hybrid recommendation given user interests + browsing history.
    Scores each state by: interest overlap + similar-to-viewed bonus.
    """
    if not ml.recommender_ready or not ml.states_data:
        return []

    scores = {sid: 0.0 for sid in ml.states_data}

    # Interest score
    for interest in (user_interests or []):
        interest_data = ml.interest_map.get(interest, {}) if ml.interest_map else {}
        for state_id, _ in interest_data.get("states", []):
            if state_id in scores:
                scores[state_id] += 2.0

    # Similarity bonus from viewed states
    state_idx = ml.item_index.get("states", {}) if ml.item_index else {}
    idx_to_id = {v: k for k, v in state_idx.items()}
    for viewed_id in (viewed_states or []):
        if viewed_id in state_idx and ml.cosine_states is not None:
            row    = state_idx[viewed_id]
            sim_row = ml.cosine_states[row]
            for i, sim_score in enumerate(sim_row):
                other_id = idx_to_id.get(i)
                if other_id and other_id != viewed_id and other_id in scores:
                    scores[other_id] += float(sim_score) * 1.5

    # Remove already-viewed
    for sid in (viewed_states or []):
        scores.pop(sid, None)

    top = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
    results = []
    for state_id, score in top:
        s = ml.states_data.get(state_id, {})
        if s:
            results.append({
                "id":          state_id,
                "name":        s.get("name", ""),
                "region":      s.get("region", ""),
                "score":       round(score, 3),
                "known_for":   s.get("known_for", [])[:3],
                "coordinates": s.get("coordinates", {}),
            })
    return results
