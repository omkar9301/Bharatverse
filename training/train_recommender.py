import os, sys, json, joblib, warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import (load_states, load_foods, load_monuments,
                                load_tourist_places, model_output_dir)
from utils.text_cleaner import clean_text

OUTPUT_DIR = model_output_dir("recommendation")

# Interests supported on the homepage
INTEREST_TAGS = ["heritage", "foodie", "adventure", "spiritual", "nature"]


# ── Helpers ───────────────────────────────────────────────────────────────────

def build_text_corpus(items: list, fields: list, weight_map: dict = None) -> list:
    
    corpus = []
    for item in items:
        parts = []
        for field in fields:
            val = item.get(field, "")
            text = ""
            if isinstance(val, list):
                text = " ".join(str(v) for v in val)
            elif isinstance(val, str):
                text = val
            elif isinstance(val, dict):
                text = " ".join(str(v) for v in val.values())

            if text:
                # Repeat high-signal fields
                repeat = weight_map.get(field, 1) if weight_map else 1
                parts.extend([clean_text(text)] * repeat)

        corpus.append(" ".join(parts))
    return corpus


def fit_tfidf_and_cosine(corpus: list, max_features: int = 2000):
    """Fit TF-IDF on corpus and compute pairwise cosine similarity matrix."""
    tfidf = TfidfVectorizer(
        max_features=max_features,
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True,
        strip_accents="unicode",
    )
    matrix = tfidf.fit_transform(corpus)
    sim    = cosine_similarity(matrix)
    return tfidf, matrix, sim


def build_index(items: list, id_field: str = "id") -> dict:
    """Build {id → row_index} mapping."""
    return {item[id_field]: i for i, item in enumerate(items)}


# ── STATE RECOMMENDER ─────────────────────────────────────────────────────────

def build_state_recommender(states: list):
    print("\n Building State Recommender...")

    corpus = build_text_corpus(
        states,
        fields=["description", "cultural_tags", "known_for", "interest_tags",
                "region", "languages", "climate", "best_time_to_visit"],
        weight_map={"cultural_tags": 4, "known_for": 3, "interest_tags": 3}
    )

    tfidf, matrix, sim = fit_tfidf_and_cosine(corpus, max_features=1500)
    index = build_index(states)

    print(f"States indexed: {len(states)}")
    print(f"TF-IDF vocab size: {len(tfidf.vocabulary_)}")

    # Verify a recommendation
    sample_state = "maharashtra"
    if sample_state in index:
        idx = index[sample_state]
        scores = list(enumerate(sim[idx]))
        scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:4]
        recs = [states[i]["name"] for i, _ in scores]
        print(f"   Sample: If you liked Maharashtra → {recs}")

    return tfidf, sim, index


# ── FOOD RECOMMENDER ─────────────────────────────────────────────────────────

def build_food_recommender(foods: list):
    print("\n Building Food Recommender...")

    corpus = build_text_corpus(
        foods,
        fields=["description", "type", "category", "spice_level", "tags",
                "ingredients", "state_id", "meal_time"],
        weight_map={"tags": 4, "type": 3, "spice_level": 2, "state_id": 2}
    )

    tfidf, matrix, sim = fit_tfidf_and_cosine(corpus, max_features=1000)
    index = build_index(foods)

    print(f"Foods indexed: {len(foods)}")

    sample_food = "misal_pav"
    if sample_food in index:
        idx = index[sample_food]
        scores = sorted(enumerate(sim[idx]), key=lambda x: x[1], reverse=True)[1:4]
        recs = [foods[i]["name"] for i, _ in scores]
        print(f"   Sample: If you liked Misal Pav → {recs}")

    return tfidf, sim, index


# ── MONUMENT RECOMMENDER ─────────────────────────────────────────────────────

def build_monument_recommender(monuments: list):
    print("\n Building Monument Recommender...")

    corpus = build_text_corpus(
        monuments,
        fields=["description", "historical_importance", "type", "category",
                "era", "dynasty", "tags", "state_id"],
        weight_map={"tags": 4, "type": 3, "category": 3, "dynasty": 2}
    )

    tfidf, matrix, sim = fit_tfidf_and_cosine(corpus, max_features=1000)
    index = build_index(monuments)

    print(f" Monuments indexed: {len(monuments)}")

    sample = "taj_mahal"
    if sample in index:
        idx = index[sample]
        scores = sorted(enumerate(sim[idx]), key=lambda x: x[1], reverse=True)[1:4]
        recs = [monuments[i]["name"] for i, _ in scores]
        print(f" Sample: If you liked Taj Mahal → {recs}")

    return tfidf, sim, index


# ── TOURIST PLACE RECOMMENDER ─────────────────────────────────────────────────

def build_tourist_recommender(places: list):
    print("\n Building Tourist Places Recommender...")

    corpus = build_text_corpus(
        places,
        fields=["description", "type", "category", "tags",
                "activities", "state_id", "best_time_to_visit"],
        weight_map={"tags": 4, "category": 3, "type": 3}
    )

    tfidf, matrix, sim = fit_tfidf_and_cosine(corpus, max_features=800)
    index = build_index(places)

    print(f"Tourist places indexed: {len(places)}")
    return tfidf, sim, index


# ── INTEREST MAP ─────────────────────────────────────────────────────────────

def build_interest_map(states: list, foods: list, monuments: list) -> dict:
    
    interest_map = {}

    for interest in INTEREST_TAGS:
        # Score states
        state_scores = []
        for s in states:
            tags = s.get("interest_tags", []) + s.get("cultural_tags", [])
            tags_lower = [t.lower() for t in tags]
            score = tags_lower.count(interest)
            # Add partial matches
            score += sum(0.5 for t in tags_lower if interest in t)
            state_scores.append((s["id"], s["name"], round(score, 2)))
        state_scores.sort(key=lambda x: x[1], reverse=True)

        # Score foods
        food_scores = []
        for f in foods:
            tags = f.get("tags", [])
            tags_lower = [t.lower() for t in tags]
            score = 1.0 if interest in tags_lower else 0.0
            if interest == "foodie":
                score = f.get("popularity_score", 5) / 10
            elif interest == "heritage":
                score = 0.8 if "traditional" in tags_lower or "iconic" in tags_lower else 0.2
            elif interest == "spiritual":
                score = 1.0 if "temple food" in tags_lower or "prasad" in tags_lower else 0.1
            food_scores.append((f["id"], f["name"], round(score, 2)))
        food_scores.sort(key=lambda x: x[2], reverse=True)

        # Score monuments
        mon_scores = []
        for m in monuments:
            tags = m.get("tags", []) + m.get("category", [])
            tags_lower = [t.lower() for t in tags]
            score = sum(1 for t in tags_lower if interest in t or t in interest)
            if m.get("unesco"):
                score += 0.5
            mon_scores.append((m["id"], m["name"], round(score, 2)))
        mon_scores.sort(key=lambda x: x[2], reverse=True)

        interest_map[interest] = {
            "states":     [(id_, name) for id_, name, _ in state_scores[:8]],
            "foods":      [(id_, name) for id_, name, _ in food_scores[:6]],
            "monuments":  [(id_, name) for id_, name, _ in mon_scores[:6]],
        }

        top_states = [name for _, name in interest_map[interest]["states"][:3]]
        print(f"   {interest:12s} → top states: {top_states}")

    return interest_map


# ── CROSS-ENTITY RECOMMENDATION ──────────────────────────────────────────────

def build_state_to_food_map(states: list, foods: list) -> dict:
    """Map each state to its top foods (used in cross-entity recommendations)."""
    state_food_map = {}
    for state in states:
        sid = state["id"]
        state_foods = [f for f in foods if f.get("state_id") == sid]
        state_food_map[sid] = [f["id"] for f in sorted(
            state_foods, key=lambda x: x.get("popularity_score", 0), reverse=True
        )]
    return state_food_map


def build_state_to_monument_map(states: list, monuments: list) -> dict:
    state_mon_map = {}
    for state in states:
        sid = state["id"]
        state_mons = [m for m in monuments if m.get("state_id") == sid]
        state_mon_map[sid] = [m["id"] for m in sorted(
            state_mons, key=lambda x: x.get("popularity_score", 0), reverse=True
        )]
    return state_mon_map


# ── SAVE ALL ARTIFACTS ───────────────────────────────────────────────────────

def save_artifacts(state_tfidf, state_sim, state_index,
                   food_tfidf,  food_sim,  food_index,
                   mon_tfidf,   mon_sim,   mon_index,
                   tour_tfidf,  tour_sim,  tour_index,
                   interest_map, state_food_map, state_mon_map,
                   states, foods, monuments, tourist_places):

    print(f"\n Saving recommendation artifacts to: {OUTPUT_DIR}")

    joblib.dump(state_sim,   os.path.join(OUTPUT_DIR, "cosine_states.pkl"))
    joblib.dump(food_sim,    os.path.join(OUTPUT_DIR, "cosine_foods.pkl"))
    joblib.dump(mon_sim,     os.path.join(OUTPUT_DIR, "cosine_monuments.pkl"))
    joblib.dump(tour_sim,    os.path.join(OUTPUT_DIR, "cosine_tourist.pkl"))

    joblib.dump(state_tfidf, os.path.join(OUTPUT_DIR, "tfidf_states.pkl"))
    joblib.dump(food_tfidf,  os.path.join(OUTPUT_DIR, "tfidf_foods.pkl"))
    joblib.dump(mon_tfidf,   os.path.join(OUTPUT_DIR, "tfidf_monuments.pkl"))
    joblib.dump(tour_tfidf,  os.path.join(OUTPUT_DIR, "tfidf_tourist.pkl"))

    # Item indices
    all_indices = {
        "states":         state_index,
        "foods":          food_index,
        "monuments":      mon_index,
        "tourist_places": tour_index,
    }
    with open(os.path.join(OUTPUT_DIR, "item_index.json"), "w") as f:
        json.dump(all_indices, f, indent=2)

    # Interest map
    with open(os.path.join(OUTPUT_DIR, "interest_map.json"), "w") as f:
        json.dump(interest_map, f, indent=2)

    # Cross-entity maps
    cross = {"state_to_foods": state_food_map, "state_to_monuments": state_mon_map}
    with open(os.path.join(OUTPUT_DIR, "cross_entity_map.json"), "w") as f:
        json.dump(cross, f, indent=2)

    # Report
    report = {
        "states_indexed":         len(states),
        "foods_indexed":          len(foods),
        "monuments_indexed":      len(monuments),
        "tourist_places_indexed": len(tourist_places),
        "interest_tags":          INTEREST_TAGS,
        "similarity_matrices": {
            "states":    f"{len(state_sim)}×{len(state_sim)}",
            "foods":     f"{len(food_sim)}×{len(food_sim)}",
            "monuments": f"{len(mon_sim)}×{len(mon_sim)}",
            "tourist":   f"{len(tour_sim)}×{len(tour_sim)}",
        }
    }
    with open(os.path.join(OUTPUT_DIR, "model_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    files = ["cosine_states.pkl", "cosine_foods.pkl", "cosine_monuments.pkl",
             "cosine_tourist.pkl", "tfidf_states.pkl", "tfidf_foods.pkl",
             "tfidf_monuments.pkl", "tfidf_tourist.pkl", "item_index.json",
             "interest_map.json", "cross_entity_map.json", "model_report.json"]
    for f in files:
        print(f"   OK  {f}")


# ── Quick inference test ──────────────────────────────────────────────────────

def test_inference(state_sim, state_index, food_sim, food_index,
                   mon_sim, mon_index, states, foods, monuments):
    print("\n Testing recommendations...")

    # State → similar states
    test_state = "maharashtra"
    if test_state in state_index:
        idx = state_index[test_state]
        scores = sorted(enumerate(state_sim[idx]), key=lambda x: x[1], reverse=True)[1:4]
        names = [states[i]["name"] for i, _ in scores]
        print(f" Maharashtra → similar states: {names}")

    # Food → similar foods
    test_food = "hyderabadi_biryani"
    if test_food in food_index:
        idx = food_index[test_food]
        scores = sorted(enumerate(food_sim[idx]), key=lambda x: x[1], reverse=True)[1:4]
        names = [foods[i]["name"] for i, _ in scores]
        print(f" Hyderabadi Biryani → similar dishes: {names}")

    # Monument → similar monuments
    test_mon = "hampi"
    if test_mon in mon_index:
        idx = mon_index[test_mon]
        scores = sorted(enumerate(mon_sim[idx]), key=lambda x: x[1], reverse=True)[1:4]
        names = [monuments[i]["name"] for i, _ in scores]
        print(f"   Hampi → similar monuments: {names}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print("  BHARATVERSE — MODEL 2: RECOMMENDATION ENGINE TRAINING")
    print("=" * 65)

    print("\n Loading datasets...")
    states   = load_states()
    foods    = load_foods()
    monuments  = load_monuments()
    tourist_places = load_tourist_places()
    print(f"   States: {len(states)} | Foods: {len(foods)} | "
          f"Monuments: {len(monuments)} | Tourist: {len(tourist_places)}")

    state_tfidf, state_sim, state_index   = build_state_recommender(states)
    food_tfidf,  food_sim,  food_index    = build_food_recommender(foods)
    mon_tfidf,   mon_sim,   mon_index     = build_monument_recommender(monuments)
    tour_tfidf,  tour_sim,  tour_index    = build_tourist_recommender(tourist_places)
    interest_map  = build_interest_map(states, foods, monuments)
    state_food_map = build_state_to_food_map(states, foods)
    state_mon_map  = build_state_to_monument_map(states, monuments)

    save_artifacts(state_tfidf, state_sim, state_index,
                   food_tfidf,  food_sim,  food_index,
                   mon_tfidf,   mon_sim,   mon_index,
                   tour_tfidf,  tour_sim,  tour_index,
                   interest_map, state_food_map, state_mon_map,
                   states, foods, monuments, tourist_places)

    test_inference(state_sim, state_index, food_sim, food_index,
                   mon_sim, mon_index, states, foods, monuments)

    print(f"\n{'='*65}")
    print("  Recommendation engine training COMPLETE")
    print(f" Output: {OUTPUT_DIR}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
