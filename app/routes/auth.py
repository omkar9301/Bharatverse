"""
BharatVerse — app/routes/auth.py
Authentication routes.

Page routes:
  GET  /login          → login page
  GET  /register       → register page
  GET  /logout         → logout + redirect home

API routes (all under /api/auth):
  POST /api/auth/register   → create account
  POST /api/auth/login      → login
  POST /api/auth/logout     → logout (clears cookie)
  GET  /api/auth/me         → current user info
  POST /api/auth/save       → save/unsave an item
  POST /api/auth/history    → log a view
  POST /api/auth/review     → submit review
  GET  /api/auth/dashboard  → full dashboard data
  POST /api/auth/interests  → update interests
"""

from flask import (Blueprint, render_template, request, jsonify,
                   redirect, url_for, make_response, current_app)
from app.services import user_db as db
from app.services.auth_helper import get_current_user, login_required
from app.services import sentiment_service as sent_svc
from app.constants import VALID_INTERESTS
import json

auth_bp = Blueprint("auth", __name__)


def _ok(data, status=200):
    return jsonify({"success": True,  "data": data}), status

def _err(msg, status=400):
    return jsonify({"success": False, "error": msg}), status


# ══════════════════════════════════════════════════════════════════
#  HTML PAGE ROUTES
# ══════════════════════════════════════════════════════════════════

@auth_bp.route("/login")
def login_page():
    user = get_current_user()
    if user:
        return redirect(url_for("main.dashboard"))
    next_url = request.args.get("next", "/dashboard")
    return render_template("login.html", next_url=next_url)


@auth_bp.route("/register")
def register_page():
    user = get_current_user()
    if user:
        return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@auth_bp.route("/logout")
def logout_page():
    token = request.cookies.get("bv_session")
    if token:
        db.delete_session(token)
    resp = make_response(redirect("/"))
    resp.delete_cookie("bv_session")
    return resp


# ══════════════════════════════════════════════════════════════════
#  API ROUTES
# ══════════════════════════════════════════════════════════════════

@auth_bp.route("/api/auth/register", methods=["POST"])
def register():
    body     = request.get_json(silent=True) or {}
    name     = body.get("name", "").strip()
    email    = body.get("email", "").strip()
    password = body.get("password", "")

    if not name or not email or not password:
        return _err("Name, email and password are required")
    if "@" not in email or "." not in email.split("@")[-1]:
        return _err("Invalid email address")

    try:
        user  = db.create_user(name, email, password)
        token = db.create_session(user["id"])

        resp = make_response(_ok({
            "id":     user["id"],
            "name":   user["name"],
            "email":  user["email"],
            "avatar": user["avatar_letter"],
        }, 201))
        resp.set_cookie("bv_session", token,
                        max_age=30*24*3600,
                        httponly=True,
                        samesite="Lax")
        return resp
    except ValueError as e:
        return _err(str(e))


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    body     = request.get_json(silent=True) or {}
    email    = body.get("email", "").strip()
    password = body.get("password", "")

    if not email or not password:
        return _err("Email and password are required")

    try:
        user  = db.login_user(email, password)
        token = db.create_session(user["id"])

        resp = make_response(_ok({
            "id":        user["id"],
            "name":      user["name"],
            "email":     user["email"],
            "avatar":    user["avatar_letter"],
            "interests": json.loads(user.get("interests", "[]")),
        }))
        resp.set_cookie("bv_session", token,
                        max_age=30*24*3600,
                        httponly=True,
                        samesite="Lax")
        return resp
    except ValueError as e:
        return _err(str(e), 401)


@auth_bp.route("/api/auth/logout", methods=["POST"])
def logout():
    token = request.cookies.get("bv_session")
    if token:
        db.delete_session(token)
    resp = make_response(_ok({"message": "Logged out"}))
    resp.delete_cookie("bv_session")
    return resp


@auth_bp.route("/api/auth/me")
def me():
    user = get_current_user()
    if not user:
        return _err("Not logged in", 401)
    return _ok({
        "id":        user["id"],
        "name":      user["name"],
        "email":     user["email"],
        "avatar":    user["avatar_letter"],
        "interests": json.loads(user.get("interests", "[]")),
        "joined":    user.get("created_at", "")[:10],
    })


# ── Save / unsave ─────────────────────────────────────────────────
@auth_bp.route("/api/auth/save", methods=["POST"])
@login_required
def toggle_save(user):
    body        = request.get_json(silent=True) or {}
    entity_id   = body.get("entity_id", "")
    entity_type = body.get("entity_type", "")
    entity_name = body.get("entity_name", "")
    action      = body.get("action", "save")   # "save" | "unsave"

    if not entity_id or not entity_type:
        return _err("entity_id and entity_type are required")

    if action == "unsave":
        db.unsave_item(user["id"], entity_id, entity_type)
        return _ok({"saved": False})
    else:
        db.save_item(user["id"], entity_id, entity_type, entity_name)
        return _ok({"saved": True})


@auth_bp.route("/api/auth/is_saved")
@login_required
def check_saved(user):
    entity_id   = request.args.get("entity_id", "")
    entity_type = request.args.get("entity_type", "")
    saved = db.is_saved(user["id"], entity_id, entity_type)
    return _ok({"saved": saved})


# ── View history ──────────────────────────────────────────────────
@auth_bp.route("/api/auth/history", methods=["POST"])
@login_required
def log_history(user):
    body        = request.get_json(silent=True) or {}
    entity_id   = body.get("entity_id", "")
    entity_type = body.get("entity_type", "state")
    entity_name = body.get("entity_name", "")
    if entity_id:
        db.log_view(user["id"], entity_id, entity_type, entity_name)
    return _ok({"logged": True})


# ── Submit review ─────────────────────────────────────────────────
@auth_bp.route("/api/auth/review", methods=["POST"])
@login_required
def submit_review(user):
    body        = request.get_json(silent=True) or {}
    entity_id   = body.get("entity_id", "")
    entity_type = body.get("entity_type", "")
    entity_name = body.get("entity_name", "")
    rating      = int(body.get("rating", 0))
    review_text = body.get("review_text", "").strip()

    if not entity_id or not review_text:
        return _err("entity_id and review_text are required")
    if not (1 <= rating <= 5):
        return _err("Rating must be between 1 and 5")
    if len(review_text) < 10:
        return _err("Review must be at least 10 characters")

    # Run sentiment analysis on the review
    ml        = current_app.ml
    sentiment = sent_svc.analyze(review_text, ml)

    db.save_review(user["id"], entity_id, entity_type, entity_name,
                   rating, review_text, sentiment)

    return _ok({
        "saved":     True,
        "sentiment": sentiment,
    }, 201)


# ── Dashboard data ────────────────────────────────────────────────
@auth_bp.route("/api/auth/dashboard")
@login_required
def dashboard_data(user):
    stats   = db.get_dashboard_stats(user["id"])
    saved   = db.get_saved_items(user["id"])
    history = db.get_view_history(user["id"], limit=10)
    reviews = db.get_user_reviews(user["id"])
    interests = json.loads(user.get("interests", "[]"))

    return _ok({
        "user":      {"name": user["name"], "avatar": user["avatar_letter"],
                      "joined": user.get("created_at","")[:10]},
        "stats":     stats,
        "saved":     saved,
        "history":   history,
        "reviews":   reviews,
        "interests": interests,
    })


# ── Update interests ──────────────────────────────────────────────
@auth_bp.route("/api/auth/interests", methods=["POST"])
@login_required
def update_interests(user):
    body      = request.get_json(silent=True) or {}
    interests = body.get("interests", [])
    interests = [i for i in interests if i in VALID_INTERESTS]
    db.update_interests(user["id"], interests)
    return _ok({"interests": interests})
