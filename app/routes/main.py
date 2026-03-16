"""
BharatVerse — app/routes/main.py
HTML page routes (served via Jinja2 templates).
"""

from flask import Blueprint, render_template, current_app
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


@main_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@main_bp.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404
