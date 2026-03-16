"""
BharatVerse — Phase 1 Master Runner
Builds ALL datasets and validates them.
Run from: bharatverse/scripts/
Usage: python run_phase1.py
"""

import json, sys, os, time

sys.path.insert(0, os.path.dirname(__file__))

from build_states import build_states_dataset
from build_festivals_foods import build_festivals_dataset, build_foods_dataset
from build_monuments_tourist import build_monuments_dataset, build_tourist_places_dataset
from build_reviews import build_reviews_dataset

RAW_DIR = "../data/raw"
PROCESSED_DIR = "../data/processed"

def validate_dataset(path, key):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    items = data.get(key, [])
    assert len(items) > 0, f"Empty dataset at {path}"
    # Check all items have an 'id' field
    missing_ids = [i for i, item in enumerate(items) if "id" not in item]
    if missing_ids:
        print(f"   ⚠️  WARNING: {len(missing_ids)} items missing 'id' in {path}")
    else:
        print(f"   ✓  Validation passed: {len(items)} records, all have IDs")
    return data

def build_cross_reference(raw_dir):
    """Build a cross-reference index: state_id → list of all content items."""
    print("\n🔗 Building cross-reference index...")
    index = {}
    
    files_and_keys = [
        ("festivals.json", "festivals"),
        ("foods.json", "foods"),
        ("monuments.json", "monuments"),
        ("tourist_places.json", "tourist_places"),
    ]

    for filename, key in files_and_keys:
        path = os.path.join(raw_dir, filename)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for item in data[key]:
            sid = item.get("state_id")
            if sid:
                if sid not in index:
                    index[sid] = {"festivals": [], "foods": [], "monuments": [], "tourist_places": []}
                index[sid][key].append(item["id"])

    # Update states.json with counts
    states_path = os.path.join(raw_dir, "states.json")
    with open(states_path, encoding="utf-8") as f:
        states_data = json.load(f)

    for state in states_data["states"]:
        sid = state["id"]
        counts = index.get(sid, {})
        state["total_categories"] = {
            "festivals": len(counts.get("festivals", [])),
            "foods": len(counts.get("foods", [])),
            "monuments": len(counts.get("monuments", [])),
            "tourist_places": len(counts.get("tourist_places", [])),
        }

    with open(states_path, "w", encoding="utf-8") as f:
        json.dump(states_data, f, indent=2, ensure_ascii=False)

    # Save cross-reference
    xref_path = os.path.join(PROCESSED_DIR, "cross_reference.json")
    with open(xref_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)

    states_with_content = sum(1 for v in index.values() if any(len(lst) > 0 for lst in v.values()))
    print(f"   ✓  Cross-reference built for {states_with_content} states → {xref_path}")
    return index

def print_summary(raw_dir):
    print("\n" + "="*60)
    print("  BHARATVERSE PHASE 1 — DATASET SUMMARY")
    print("="*60)
    files = {
        "states.json":        ("states", "States / UTs"),
        "festivals.json":     ("festivals", "Festival records"),
        "foods.json":         ("foods", "Food / dish records"),
        "monuments.json":     ("monuments", "Monument records"),
        "tourist_places.json":("tourist_places", "Tourist place records"),
        "reviews.json":       ("reviews", "Synthetic reviews (training data)"),
    }
    total_records = 0
    for filename, (key, label) in files.items():
        path = os.path.join(raw_dir, filename)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        count = len(data.get(key, []))
        total_records += count
        size_kb = os.path.getsize(path) // 1024
        print(f"  {label:<35s} {count:>5d} records  ({size_kb} KB)")
    print("-"*60)
    print(f"  {'TOTAL RECORDS':<35s} {total_records:>5d}")
    print("="*60)
    print("\n📂 Output directory:", os.path.abspath(raw_dir))
    print("🚀 Phase 1 COMPLETE. Ready for Phase 2: Model Training.\n")

def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("="*60)
    print("  BHARATVERSE — PHASE 1: DATASET BUILDER")
    print("="*60 + "\n")

    start = time.time()

    print("📦 Building States Master Dataset...")
    build_states_dataset(f"{RAW_DIR}/states.json")
    validate_dataset(f"{RAW_DIR}/states.json", "states")

    print("\n🎊 Building Festivals Dataset...")
    build_festivals_dataset(f"{RAW_DIR}/festivals.json")
    validate_dataset(f"{RAW_DIR}/festivals.json", "festivals")

    print("\n🍛 Building Foods Dataset...")
    build_foods_dataset(f"{RAW_DIR}/foods.json")
    validate_dataset(f"{RAW_DIR}/foods.json", "foods")

    print("\n🏛️  Building Monuments Dataset...")
    build_monuments_dataset(f"{RAW_DIR}/monuments.json")
    validate_dataset(f"{RAW_DIR}/monuments.json", "monuments")

    print("\n🌿 Building Tourist Places Dataset...")
    build_tourist_places_dataset(f"{RAW_DIR}/tourist_places.json")
    validate_dataset(f"{RAW_DIR}/tourist_places.json", "tourist_places")

    print("\n📝 Building Synthetic Reviews Dataset (training data)...")
    build_reviews_dataset(f"{RAW_DIR}/reviews.json", num_reviews_per_entity=50)
    validate_dataset(f"{RAW_DIR}/reviews.json", "reviews")

    build_cross_reference(RAW_DIR)

    elapsed = time.time() - start
    print_summary(RAW_DIR)
    print(f"⏱️  Total build time: {elapsed:.1f}s")

if __name__ == "__main__":
    main()
