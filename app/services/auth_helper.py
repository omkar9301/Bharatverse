"""
BharatVerse — app/services/auth_helper.py
Thin wrapper used by all routes to get the logged-in user.
"""

from functools import wraps
from flask import request, jsonify, redirect, url_for
from app.services.user_db import get_user_from_token


def get_current_user() -> dict | None:
    """Read session token from cookie and return user dict, or None."""
    token = request.cookies.get("bv_session")
    return get_user_from_token(token) if token else None


def login_required(f):
    """
    Decorator for API routes that need authentication.
    Returns 401 JSON if not logged in.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"success": False, "error": "Login required"}), 401
        return f(*args, user=user, **kwargs)
    return decorated


def login_required_page(f):
    """
    Decorator for HTML page routes that need authentication.
    Redirects to login page if not logged in.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return redirect(url_for("auth.login_page") + "?next=" + request.path)
        return f(*args, user=user, **kwargs)
    return decorated
