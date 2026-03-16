"""
BharatVerse — app/services/sentiment_service.py
Runs sentiment analysis on review text using trained model.
Falls back to VADER-only if sklearn model is unavailable.
"""

import re
import numpy as np
from scipy.sparse import hstack, csr_matrix


def _clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-z0-9\s\'.,!?-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _vader_score(text: str) -> dict:
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyser = SentimentIntensityAnalyzer()
        scores = analyser.polarity_scores(text)
        compound = scores["compound"]
        if compound >= 0.05:
            label = "positive"
        elif compound <= -0.05:
            label = "negative"
        else:
            label = "neutral"
        return {
            "label":     label,
            "compound":  round(compound, 4),
            "pos":       round(scores["pos"], 4),
            "neg":       round(scores["neg"], 4),
            "neu":       round(scores["neu"], 4),
            "source":    "vader_fallback",
        }
    except ImportError:
        return {"label": "neutral", "compound": 0.0, "pos": 0.0,
                "neg": 0.0, "neu": 1.0, "source": "default_fallback"}


def analyze(text: str, ml) -> dict:
    """
    Analyze sentiment of a review text.

    Returns:
        {
            "label":      "positive" | "neutral" | "negative",
            "confidence": 0.0–1.0,
            "scores":     {"positive": float, "neutral": float, "negative": float},
            "compound":   float,   # VADER compound score
            "source":     "ml_model" | "vader_fallback"
        }
    """
    if not text or not text.strip():
        return {"label": "neutral", "confidence": 1.0,
                "scores": {}, "compound": 0.0, "source": "empty_input"}

    cleaned = _clean(text)

    # ── Full ML pipeline ──────────────────────────────────────────
    if ml.sentiment_ready:
        try:
            tfidf_feats = ml.tfidf_vectorizer.transform([cleaned])
            try:
                from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
                analyser = SentimentIntensityAnalyzer()
                vs = analyser.polarity_scores(cleaned)
                vader_sparse = csr_matrix([[vs["compound"], vs["pos"], vs["neg"]]])
                feats = hstack([tfidf_feats, vader_sparse])
                compound = vs["compound"]
            except ImportError:
                feats    = tfidf_feats
                compound = 0.0

            pred_idx = ml.sentiment_model.predict(feats)[0]
            proba    = ml.sentiment_model.predict_proba(feats)[0]
            label    = ml.label_encoder.classes_[pred_idx]
            classes  = list(ml.label_encoder.classes_)
            scores   = {c: round(float(p), 4) for c, p in zip(classes, proba)}

            return {
                "label":      label,
                "confidence": round(float(max(proba)), 4),
                "scores":     scores,
                "compound":   round(compound, 4),
                "source":     "ml_model",
            }
        except Exception as e:
            pass   # fall through to VADER

    # ── VADER fallback ────────────────────────────────────────────
    result = _vader_score(cleaned)
    return {
        "label":      result["label"],
        "confidence": min(abs(result["compound"]) + 0.5, 1.0),
        "scores":     {"positive": result["pos"], "neutral": result["neu"],
                       "negative": result["neg"]},
        "compound":   result["compound"],
        "source":     result["source"],
    }


def batch_analyze(reviews: list, ml) -> dict:
    """
    Analyze a list of review dicts [{text, rating, ...}].
    Returns aggregate stats + per-review labels.
    """
    results = []
    for rev in reviews:
        text   = rev.get("review_text", rev.get("text", ""))
        result = analyze(text, ml)
        results.append({**rev, "sentiment": result})

    if not results:
        return {"reviews": [], "aggregate": {}}

    labels    = [r["sentiment"]["label"] for r in results]
    pos_count = labels.count("positive")
    neg_count = labels.count("negative")
    neu_count = labels.count("neutral")
    total     = len(labels)

    compounds = [r["sentiment"]["compound"] for r in results]
    avg_comp  = round(sum(compounds) / total, 4)

    if avg_comp >= 0.05:
        overall = "positive"
    elif avg_comp <= -0.05:
        overall = "negative"
    else:
        overall = "neutral"

    return {
        "reviews": results,
        "aggregate": {
            "total":         total,
            "positive":      pos_count,
            "negative":      neg_count,
            "neutral":       neu_count,
            "positive_pct":  round(pos_count / total * 100, 1),
            "negative_pct":  round(neg_count / total * 100, 1),
            "avg_compound":  avg_comp,
            "overall_label": overall,
        }
    }
