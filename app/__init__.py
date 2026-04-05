"""
BharatVerse — app/__init__.py
Flask Application Factory
"""

import os
from flask import Flask
from flask_cors import CORS
from config.settings import get_config

# Absolute path to the bharatverse/ project root (one level above app/)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(config_name: str = "development") -> Flask:
    app = Flask(
        __name__,
        template_folder=os.path.join(_PROJECT_ROOT, "templates"),
        static_folder=os.path.join(_PROJECT_ROOT, "static")
    )

    # Load config
    config = get_config(config_name)
    app.config.from_object(config)

    # Enable CORS for all API routes
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ── Register blueprints ────────────────────────────────────────
    from app.routes.main   import main_bp
    from app.routes.api    import api_bp
    from app.routes.states import states_bp
    from app.routes.chat   import chat_bp
    from app.routes.auth   import auth_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp,    url_prefix="/api")
    app.register_blueprint(states_bp, url_prefix="/api/states")
    app.register_blueprint(chat_bp,   url_prefix="/api/chat")
    app.register_blueprint(auth_bp)

    # ── Load ML models into app context ───────────────────────────
    from app.services.model_loader import ModelLoader
    loader = ModelLoader(app.config["MODELS_DIR"])
    app.ml = loader.load_all()

    # ── Initialise user database ───────────────────────────────────
    from app.services.user_db import init_db
    init_db()

    return app
