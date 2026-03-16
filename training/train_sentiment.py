import os, sys, json, joblib, warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (classification_report, confusion_matrix,
                              accuracy_score, f1_score)

# VADER
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    print(" vaderSentiment not installed. Run: pip install vaderSentiment")
    print("   Continuing with TF-IDF only (slightly lower accuracy).")
    VADER_AVAILABLE = False

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import load_reviews, model_output_dir
from utils.text_cleaner import clean_text

OUTPUT_DIR = model_output_dir("sentiment")


# ── Step 1: Load & prepare data ───────────────────────────────────────────────

def load_and_prepare():
    print("\n Loading reviews dataset...")
    df = load_reviews()
    print(f"   Total reviews loaded: {len(df)}")

    # Clean text
    print(" Cleaning text...")
    df["clean_text"] = df["review_text"].apply(
        lambda t: clean_text(t, remove_stopwords=False, stem=False)
    )

    # Encode labels
    le = LabelEncoder()
    df["label_encoded"] = le.fit_transform(df["sentiment_label"])
    print(f"   Label classes: {list(le.classes_)}")

    # Distribution
    dist = df["sentiment_label"].value_counts()
    print("   Sentiment distribution:")
    for label, count in dist.items():
        print(f"     {label:10s}: {count:5d} ({count/len(df)*100:.1f}%)")

    return df, le


# ── Step 2: VADER feature extraction ─────────────────────────────────────────

def get_vader_features(texts: list) -> np.ndarray:
    """Compute VADER compound, positive, negative scores for each text."""
    if not VADER_AVAILABLE:
        return np.zeros((len(texts), 3))

    analyser = SentimentIntensityAnalyzer()
    features = []
    for text in texts:
        scores = analyser.polarity_scores(text)
        features.append([scores["compound"], scores["pos"], scores["neg"]])
    return np.array(features)


# ── Step 3: Build combined feature matrix ────────────────────────────────────

def build_features(df: pd.DataFrame):
    """Combine TF-IDF + VADER into a single feature matrix."""
    print("\n Building feature matrix...")

    # TF-IDF vectorizer
    tfidf = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),       # unigrams + bigrams
        min_df=2,                  # ignore very rare terms
        max_df=0.95,               # ignore near-universal terms
        sublinear_tf=True,         # apply log normalisation
        strip_accents="unicode",
    )
    tfidf_matrix = tfidf.fit_transform(df["clean_text"])
    print(f"   TF-IDF matrix shape: {tfidf_matrix.shape}")

    # VADER features
    vader_feats = get_vader_features(df["clean_text"].tolist())
    vader_sparse = csr_matrix(vader_feats)
    print(f"   VADER features shape: {vader_feats.shape}")

    # Combine
    X = hstack([tfidf_matrix, vader_sparse])
    print(f"   Combined feature matrix: {X.shape}")

    return X, tfidf


# ── Step 4: Train model ───────────────────────────────────────────────────────

def train_model(X, y):
    """Train Logistic Regression with cross-validation."""
    print("\n Training Logistic Regression...")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Train size: {X_train.shape[0]} | Test size: {X_test.shape[0]}")

    clf = LogisticRegression(
        C=1.0,
        max_iter=1000,
        solver="lbfgs",
        multi_class="multinomial",
        random_state=42,
        class_weight="balanced",   # handles class imbalance
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)

    # Cross-validation
    print("\n Running 5-fold cross-validation...")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(clf, X_train, y_train, cv=cv, scoring="f1_macro", n_jobs=-1)
    print(f" CV F1 (macro): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    return clf, X_train, X_test, y_train, y_test


# ── Step 5: Evaluate ─────────────────────────────────────────────────────────

def evaluate(clf, tfidf, X_test, y_test, le):
    """Evaluate model and extract top features per class."""
    print("\n Evaluating on held-out test set...")
    y_pred = clf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    f1  = f1_score(y_test, y_pred, average="macro")
    cm  = confusion_matrix(y_test, y_pred).tolist()

    print(f"\n   Accuracy : {acc:.4f} ({acc*100:.1f}%)")
    print(f"   F1 Macro : {f1:.4f}")
    print("\n   Per-class report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Top features per class
    feature_names = tfidf.get_feature_names_out()
    # Append VADER feature names
    all_features = list(feature_names) + ["vader_compound", "vader_pos", "vader_neg"]
    top_features = {}
    for i, class_name in enumerate(le.classes_):
        coefs = clf.coef_[i]
        top_idx = np.argsort(coefs)[-15:][::-1]
        top_features[class_name] = [all_features[j] for j in top_idx if j < len(all_features)]

    print("\n Top predictive words per sentiment:")
    for cls, words in top_features.items():
        print(f"     {cls:10s}: {', '.join(words[:8])}")

    return {
        "accuracy": round(acc, 4),
        "f1_macro": round(f1, 4),
        "confusion_matrix": cm,
        "class_labels": list(le.classes_),
        "top_features": top_features,
        "test_size": len(y_test),
    }


# ── Step 6: Save artifacts ────────────────────────────────────────────────────

def save_artifacts(clf, tfidf, le, report):
    """Save all model artifacts for Flask integration."""
    print(f"\n Saving model artifacts to: {OUTPUT_DIR}")

    joblib.dump(clf,   os.path.join(OUTPUT_DIR, "sentiment_model.pkl"))
    joblib.dump(tfidf, os.path.join(OUTPUT_DIR, "tfidf_vectorizer.pkl"))
    joblib.dump(le,    os.path.join(OUTPUT_DIR, "label_encoder.pkl"))

    with open(os.path.join(OUTPUT_DIR, "model_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("sentiment_model.pkl")
    print("tfidf_vectorizer.pkl")
    print("label_encoder.pkl")
    print("model_report.json")


# ── Step 7: Quick inference test ─────────────────────────────────────────────

def test_inference(clf, tfidf, le):
    """Verify the saved model works with a few test sentences."""
    print("\n Testing inference with sample reviews...")
    test_sentences = [
        "The Taj Mahal is absolutely breathtaking, best monument I have ever visited!",
        "The food was okay, nothing special but not bad either.",
        "Terrible experience, the guide was rude and the place was dirty.",
        "Hyderabadi Biryani here is legendary, best I've had in my life!",
        "Overcrowded and overrated. Don't waste your money.",
        "Average visit to Hawa Mahal. Expected more based on photos.",
    ]
    expected = ["positive", "neutral", "negative", "positive", "negative", "neutral"]

    for i, (text, exp) in enumerate(zip(test_sentences, expected)):
        cleaned = clean_text(text)
        tfidf_feats = tfidf.transform([cleaned])
        if VADER_AVAILABLE:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            analyser = SentimentIntensityAnalyzer()
            scores = analyser.polarity_scores(cleaned)
            vader_feats = csr_matrix([[scores["compound"], scores["pos"], scores["neg"]]])
            feats = hstack([tfidf_feats, vader_feats])
        else:
            feats = tfidf_feats
        pred_idx = clf.predict(feats)[0]
        pred_label = le.classes_[pred_idx]
        proba = clf.predict_proba(feats)[0]
        confidence = round(max(proba) * 100, 1)
        status = "OK" if pred_label == exp else "NOT"
        print(f"   {status} [{confidence:5.1f}%] Predicted: {pred_label:9s} | Text: {text[:55]}...")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print("  BHARATVERSE — MODEL 1: SENTIMENT ANALYSIS TRAINING")
    print("=" * 65)

    df, le           = load_and_prepare()
    X, tfidf         = build_features(df)
    y                = df["label_encoded"].values
    clf, *split_data = train_model(X, y)
    _, X_test, _, y_test = split_data
    report           = evaluate(clf, tfidf, X_test, y_test, le)
    save_artifacts(clf, tfidf, le, report)
    test_inference(clf, tfidf, le)

    print(f"\n{'='*65}")
    print(f" Sentiment model training COMPLETE")
    print(f" Accuracy: {report['accuracy']*100:.1f}%  |  F1 Macro: {report['f1_macro']:.4f}")
    print(f" Output: {OUTPUT_DIR}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
