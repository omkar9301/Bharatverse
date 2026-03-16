"""
BharatVerse — utils/text_cleaner.py
Text preprocessing utilities for NLP pipelines.
Used by sentiment model and chatbot RAG.
"""

import re
import string
import unicodedata

# ── Optional NLTK stopwords (falls back gracefully if not downloaded) ─────────
try:
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer
    import nltk
    nltk.download("stopwords", quiet=True)
    nltk.download("punkt", quiet=True)
    STOP_WORDS = set(stopwords.words("english"))
    STEMMER = PorterStemmer()
    NLTK_AVAILABLE = True
except Exception:
    STOP_WORDS = set()
    STEMMER = None
    NLTK_AVAILABLE = False


def clean_text(text: str, remove_stopwords: bool = False, stem: bool = False) -> str:
    """
    Clean raw review or description text for NLP.

    Steps:
    1. Unicode normalise
    2. Lowercase
    3. Remove URLs, emails, special characters
    4. Remove extra whitespace
    5. Optionally remove stopwords
    6. Optionally stem
    """
    if not isinstance(text, str):
        return ""

    # Normalise unicode (handles Indian script characters in mixed text)
    text = unicodedata.normalize("NFKD", text)

    # Lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)

    # Remove email addresses
    text = re.sub(r"\S+@\S+", "", text)

    # Keep only alphanumeric + basic punctuation
    text = re.sub(r"[^a-z0-9\s\'.,!?-]", " ", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Optionally remove stopwords
    if remove_stopwords and NLTK_AVAILABLE:
        tokens = text.split()
        tokens = [t for t in tokens if t not in STOP_WORDS]
        text = " ".join(tokens)

    # Optionally stem
    if stem and STEMMER:
        tokens = text.split()
        tokens = [STEMMER.stem(t) for t in tokens]
        text = " ".join(tokens)

    return text


def extract_keywords(text: str, top_n: int = 5) -> list:
    """
    Simple keyword extractor: returns top N words by frequency
    after removing stopwords. Used for sentiment tag extraction.
    """
    cleaned = clean_text(text, remove_stopwords=True)
    tokens = cleaned.split()

    freq = {}
    for t in tokens:
        if len(t) > 3:  # skip very short words
            freq[t] = freq.get(t, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:top_n]]


def build_document_from_item(item: dict, item_type: str) -> str:
    """
    Convert a JSON data item into a single text document for embedding.
    Used by the chatbot RAG pipeline to build the FAISS index.
    """
    parts = []

    if item_type == "state":
        parts.append(f"State: {item.get('name', '')}")
        parts.append(f"Region: {item.get('region', '')}")
        parts.append(f"Capital: {item.get('capital', '')}")
        parts.append(item.get("description", ""))
        parts.append("Known for: " + ", ".join(item.get("known_for", [])))
        parts.append("Cultural tags: " + ", ".join(item.get("cultural_tags", [])))
        parts.append(f"Best time to visit: {item.get('best_time_to_visit', '')}")
        parts.append("UNESCO sites: " + ", ".join(item.get("unesco_sites", [])))
        parts.append("Languages: " + ", ".join(item.get("languages", [])))

    elif item_type == "food":
        parts.append(f"Dish: {item.get('name', '')}")
        parts.append(f"State: {item.get('state_id', '').replace('_', ' ').title()}")
        parts.append(f"Type: {item.get('type', '')} | Category: {item.get('category', '')}")
        parts.append(f"Vegetarian: {item.get('is_vegetarian', False)}")
        parts.append(f"Spice level: {item.get('spice_level', '')}")
        parts.append(f"Price: {item.get('price_range', '')}")
        parts.append(item.get("description", ""))
        parts.append("Ingredients: " + ", ".join(item.get("ingredients", [])))
        parts.append("Best places: " + ", ".join(item.get("best_places", [])))

    elif item_type == "festival":
        parts.append(f"Festival: {item.get('name', '')}")
        parts.append(f"State: {item.get('state_id', '').replace('_', ' ').title()}")
        parts.append(f"Month: {item.get('month', '')} | Duration: {item.get('duration_days', '')} days")
        parts.append(f"Type: {item.get('type', '')}")
        parts.append(item.get("significance", ""))
        parts.append(item.get("regional_variations", ""))
        parts.append("Rituals: " + ", ".join(item.get("rituals", [])))

    elif item_type == "monument":
        parts.append(f"Monument: {item.get('name', '')}")
        parts.append(f"State: {item.get('state_id', '').replace('_', ' ').title()}")
        parts.append(f"City: {item.get('city', '')}")
        parts.append(f"Type: {item.get('type', '')} | Era: {item.get('era', '')}")
        parts.append(f"Dynasty: {item.get('dynasty', '')} | Built by: {item.get('built_by', '')}")
        parts.append(item.get("description", ""))
        parts.append(item.get("historical_importance", ""))
        parts.append(f"Best time: {item.get('best_time', '')}")
        parts.append(f"UNESCO: {item.get('unesco', False)}")

    elif item_type == "tourist_place":
        parts.append(f"Place: {item.get('name', '')}")
        parts.append(f"State: {item.get('state_id', '').replace('_', ' ').title()}")
        parts.append(f"Type: {item.get('type', '')}")
        parts.append(item.get("description", ""))
        parts.append(f"Best time: {item.get('best_time_to_visit', '')}")
        parts.append("Activities: " + ", ".join(item.get("activities", [])))
        parts.append("Travel tips: " + " | ".join(item.get("travel_tips", [])))

    return " | ".join(p for p in parts if p.strip())
