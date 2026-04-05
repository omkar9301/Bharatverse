"""
BharatVerse — app/routes/main.py
HTML page routes (served via Jinja2 templates).
"""

from flask import Blueprint, redirect, render_template, current_app, url_for
from app.services import data_service, recommendation_service as rec_svc

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    ml     = current_app.ml
    states = data_service.get_all_states(ml)
    return render_template("index.html", states=states)


@main_bp.route("/state/<state_id>")
def state_page(state_id: str):
    ml    = current_app.ml
    state = data_service.get_state_detail(state_id, ml)
    if not state:
        return render_template("404.html"), 404
    recs  = rec_svc.for_state(state_id, ml)
    return render_template("state.html", state=state, recommendations=recs)


@main_bp.route("/explore")
def explore():
    ml = current_app.ml
    return render_template("explore.html",
                           trending=rec_svc.trending(ml, top_n=8))

@main_bp.route("/categories")
def categories_page():
    return render_template("categories.html")


@main_bp.route("/dashboard")
def dashboard():
    from app.services.auth_helper import get_current_user
    user = get_current_user()
    if not user:
        return redirect(url_for("auth.login_page") + "?next=/dashboard")
    return render_template("dashboard.html")

@main_bp.route("/food/<food_id>")
def food_page(food_id: str):
    ml   = current_app.ml
    food = data_service.get_food_detail(food_id, ml)
    if not food:
        return render_template("404.html"), 404
    similar = rec_svc.similar_foods(food_id, ml, top_n=4)
    return render_template("food_detail.html", food=food, similar=similar)

@main_bp.route("/monument/<monument_id>")
def monument_page(monument_id: str):
    ml  = current_app.ml
    mon = data_service.get_monument_detail(monument_id, ml)
    if not mon:
        return render_template("404.html"), 404
    similar = rec_svc.similar_monuments(monument_id, ml, top_n=4)
    return render_template("monument_detail.html", monument=mon, similar=similar)

@main_bp.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404
