"""
BharatVerse — config/settings.py
Environment configurations
"""

import os

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR   = os.path.join(BASE_DIR, "data", "raw")
MODELS_DIR = os.path.join(BASE_DIR, "models")


class BaseConfig:
    SECRET_KEY    = os.environ.get("SECRET_KEY", "bharatverse-dev-secret-2024")
    DATA_DIR      = DATA_DIR
    MODELS_DIR    = MODELS_DIR
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit

    # Chatbot
    LLM_PROVIDER   = os.environ.get("LLM_PROVIDER", "groq")   # groq | openai | gemini | local
    GROQ_API_KEY   = os.environ.get("GROQ_API_KEY", "")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    LLM_MODEL      = os.environ.get("LLM_MODEL", "llama3-8b-8192")  # used for groq
    RAG_TOP_K      = 5          # how many chunks to retrieve per query
    MAX_TOKENS     = 512


class DevelopmentConfig(BaseConfig):
    DEBUG   = True
    TESTING = False


class ProductionConfig(BaseConfig):
    DEBUG   = False
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-in-production!")


class TestingConfig(BaseConfig):
    DEBUG   = True
    TESTING = True


_configs = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
    "testing":     TestingConfig,
}


def get_config(name: str = "development"):
    return _configs.get(name, DevelopmentConfig)
