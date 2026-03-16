"""
BharatVerse — app/services/model_loader.py
Loads all trained Phase 2 models into memory at Flask startup.
Gracefully degrades if a model file is missing.
"""

import os, json, pickle, joblib
import numpy as np


class MLModels:
    """Container for all loaded ML models — attached to app.ml"""

    # Sentiment
    sentiment_model    = None
    tfidf_vectorizer   = None
    label_encoder      = None

    # Recommender
    cosine_states      = None
    cosine_foods       = None
    cosine_monuments   = None
    cosine_tourist     = None
    tfidf_states       = None
    tfidf_foods        = None
    tfidf_monuments    = None
    tfidf_tourist      = None
    item_index         = None   # dict: {entity_type: {id: row_idx}}
    interest_map       = None   # dict: {interest: {states, foods, monuments}}
    cross_entity_map   = None

    # RAG
    faiss_index        = None
    corpus_chunks      = None
    rag_metadata       = None
    embedding_model    = None   # sentence-transformers model (loaded lazily)

    # Raw data (kept in memory for fast lookups)
    states_data        = None
    foods_data         = None
    monuments_data     = None
    festivals_data     = None
    tourist_data       = None

    # Flags
    sentiment_ready    = False
    recommender_ready  = False
    rag_ready          = False


class ModelLoader:

    def __init__(self, models_dir: str):
        self.models_dir = models_dir
        self.data_dir   = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(
                os.path.abspath(__file__)))),
            "data", "raw"
        )

    def _path(self, *parts):
        return os.path.join(self.models_dir, *parts)

    def _safe_load_joblib(self, *path_parts, label=""):
        path = self._path(*path_parts)
        if not os.path.exists(path):
            print(f"   ⚠️   Missing: {path}  [{label}]")
            return None
        try:
            obj = joblib.load(path)
            print(f"   ✓   Loaded: {os.path.basename(path)}")
            return obj
        except Exception as e:
            print(f"   ✗   Failed to load {path}: {e}")
            return None

    def _safe_load_json(self, *path_parts, label=""):
        path = self._path(*path_parts)
        if not os.path.exists(path):
            print(f"   ⚠️   Missing: {path}  [{label}]")
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def _safe_load_pickle(self, *path_parts, label=""):
        path = self._path(*path_parts)
        if not os.path.exists(path):
            print(f"   ⚠️   Missing: {path}  [{label}]")
            return None
        with open(path, "rb") as f:
            return pickle.load(f)

    def _load_raw_data(self, m: MLModels):
        print("\n📂 Loading raw datasets into memory...")
        def load_json(filename, key):
            path = os.path.join(self.data_dir, filename)
            if not os.path.exists(path):
                return []
            with open(path, encoding="utf-8") as f:
                return json.load(f).get(key, [])

        m.states_data    = {s["id"]: s for s in load_json("states.json",        "states")}
        m.foods_data     = {f["id"]: f for f in load_json("foods.json",         "foods")}
        m.monuments_data = {mn["id"]: mn for mn in load_json("monuments.json",  "monuments")}
        m.festivals_data = {fv["id"]: fv for fv in load_json("festivals.json",  "festivals")}
        m.tourist_data   = {t["id"]: t for t in load_json("tourist_places.json","tourist_places")}

        print(f"   States: {len(m.states_data)} | Foods: {len(m.foods_data)} | "
              f"Monuments: {len(m.monuments_data)} | Festivals: {len(m.festivals_data)}")

    def _load_sentiment(self, m: MLModels):
        print("\n🎭 Loading Sentiment Model...")
        m.sentiment_model  = self._safe_load_joblib("sentiment", "sentiment_model.pkl",   label="LR classifier")
        m.tfidf_vectorizer = self._safe_load_joblib("sentiment", "tfidf_vectorizer.pkl",  label="TF-IDF")
        m.label_encoder    = self._safe_load_joblib("sentiment", "label_encoder.pkl",     label="LabelEncoder")
        m.sentiment_ready  = all([m.sentiment_model, m.tfidf_vectorizer, m.label_encoder])
        status = "✅ ready" if m.sentiment_ready else "⚠️  degraded (returning defaults)"
        print(f"   Sentiment model: {status}")

    def _load_recommender(self, m: MLModels):
        print("\n🎯 Loading Recommendation Engine...")
        m.cosine_states    = self._safe_load_joblib("recommendation", "cosine_states.pkl")
        m.cosine_foods     = self._safe_load_joblib("recommendation", "cosine_foods.pkl")
        m.cosine_monuments = self._safe_load_joblib("recommendation", "cosine_monuments.pkl")
        m.cosine_tourist   = self._safe_load_joblib("recommendation", "cosine_tourist.pkl")
        m.tfidf_states     = self._safe_load_joblib("recommendation", "tfidf_states.pkl")
        m.tfidf_foods      = self._safe_load_joblib("recommendation", "tfidf_foods.pkl")
        m.tfidf_monuments  = self._safe_load_joblib("recommendation", "tfidf_monuments.pkl")
        m.tfidf_tourist    = self._safe_load_joblib("recommendation", "tfidf_tourist.pkl")
        m.item_index       = self._safe_load_json  ("recommendation", "item_index.json")
        m.interest_map     = self._safe_load_json  ("recommendation", "interest_map.json")
        m.cross_entity_map = self._safe_load_json  ("recommendation", "cross_entity_map.json")
        m.recommender_ready = all([m.cosine_states is not None, m.item_index is not None, m.interest_map is not None])
        status = "✅ ready" if m.recommender_ready else "⚠️  degraded"
        print(f"   Recommender: {status}")

    def _load_rag(self, m: MLModels):
        print("\n🤖 Loading Chatbot RAG...")
        try:
            import faiss
            idx_path = self._path("chatbot_rag", "faiss_index.bin")
            if os.path.exists(idx_path):
                m.faiss_index = faiss.read_index(idx_path)
                print(f"   ✓   FAISS index: {m.faiss_index.ntotal} vectors")
            else:
                print(f"   ⚠️   FAISS index not found")
        except ImportError:
            print("   ⚠️   faiss not installed — chatbot in keyword-only mode")

        m.corpus_chunks = self._safe_load_pickle("chatbot_rag", "corpus_chunks.pkl")
        m.rag_metadata  = self._safe_load_json  ("chatbot_rag", "embeddings_metadata.json")
        m.rag_ready     = all([m.faiss_index, m.corpus_chunks, m.rag_metadata])
        status = "✅ ready" if m.rag_ready else "⚠️  degraded (keyword fallback)"
        print(f"   RAG pipeline: {status}")

    def load_all(self) -> MLModels:
        print("\n" + "="*55)
        print("  BharatVerse — Loading ML Models")
        print("="*55)
        m = MLModels()
        self._load_raw_data(m)
        self._load_sentiment(m)
        self._load_recommender(m)
        self._load_rag(m)
        print("\n" + "="*55)
        ready = sum([m.sentiment_ready, m.recommender_ready, m.rag_ready])
        print(f"  {ready}/3 models ready  |  Flask starting...\n")
        return m
