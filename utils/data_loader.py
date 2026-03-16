"""
BharatVerse — utils/data_loader.py
Shared utility: loads all Phase 1 JSON datasets.
Used by all three training scripts.
"""

import json
import os
import pandas as pd

# ── Path resolution ───────────────────────────────────────────────────────────
# This file lives in bharatverse/utils/
# Data lives in  bharatverse/data/raw/
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR    = os.path.join(BASE_DIR, "data", "raw")
MODELS_DIR = os.path.join(BASE_DIR, "models")


def _load(filename: str, key: str) -> list:
    path = os.path.join(RAW_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"\n❌  File not found: {path}"
            f"\n   Make sure you ran Phase 1 first (scripts/run_phase1.py)"
        )
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data[key]


def load_states() -> list:
    return _load("states.json", "states")


def load_festivals() -> list:
    return _load("festivals.json", "festivals")


def load_foods() -> list:
    return _load("foods.json", "foods")


def load_monuments() -> list:
    return _load("monuments.json", "monuments")


def load_tourist_places() -> list:
    return _load("tourist_places.json", "tourist_places")


def load_reviews() -> pd.DataFrame:
    """Load reviews as a pandas DataFrame (used for sentiment training)."""
    csv_path = os.path.join(RAW_DIR, "reviews.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"reviews.csv not found at {csv_path}")
    df = pd.read_csv(csv_path)
    # Drop rows with missing text or label
    df = df.dropna(subset=["review_text", "sentiment_label"])
    df["review_text"] = df["review_text"].astype(str)
    return df


def load_all_content() -> dict:
    """Load everything into a single dict — used by chatbot RAG builder."""
    return {
        "states":         load_states(),
        "festivals":      load_festivals(),
        "foods":          load_foods(),
        "monuments":      load_monuments(),
        "tourist_places": load_tourist_places(),
    }


def model_output_dir(model_name: str) -> str:
    """Return (and create if needed) the output directory for a model."""
    path = os.path.join(MODELS_DIR, model_name)
    os.makedirs(path, exist_ok=True)
    return path
