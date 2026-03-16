"""
BharatVerse — app/routes/states.py
State-specific REST API endpoints.
All routes prefixed with /api/states

GET  /api/states/                          → all states (map data)
GET  /api/states/<state_id>                → full state detail
GET  /api/states/<state_id>/foods          → foods for state
GET  /api/states/<state_id>/monuments      → monuments for state
GET  /api/states/<state_id>/festivals      → festivals for state
GET  /api/states/<state_id>/tourist        → tourist places for state
GET  /api/states/<state_id>/recommend      → cross-entity recommendations
GET  /api/states/food/<food_id>            → food item detail
GET  /api/states/monument/<monument_id>    → monument detail
GET  /api/states/festival/<festival_id>    → festival detail
"""

from flask import Blueprint, jsonify, request, current_app
from app.services import data_service as ds
from app.services import recommendation_service as rec_svc

states_bp = Blueprint("states", __name__)


def _ok(data, status=200):
    return jsonify({"success": True,  "data": data}), status

def _err(msg, status=400):
    return jsonify({"success": False, "error": msg}), status

def _404(entity):
    return _err(f"{entity} not found", 404)


# ── All states (for India map) ────────────────────────────────────────────────
@states_bp.route("/")
def all_states():
    ml     = current_app.ml
    states = ds.get_all_states(ml)
    return _ok({"total": len(states), "states": states})


# ── Full state detail ─────────────────────────────────────────────────────────
@states_bp.route("/<state_id>")
def state_detail(state_id: str):
    ml    = current_app.ml
    state = ds.get_state_detail(state_id, ml)
    if not state:
        return _404("State")
    return _ok(state)


# ── State categories ──────────────────────────────────────────────────────────
@states_bp.route("/<state_id>/foods")
def state_foods(state_id: str):
    ml = current_app.ml
    if state_id not in ml.states_data:
        return _404("State")
    foods = [f for f in ml.foods_data.values() if f.get("state_id") == state_id]
    # Optional filters
    veg_only = request.args.get("veg")
    if veg_only == "true":
        foods = [f for f in foods if f.get("is_vegetarian")]
    spice = request.args.get("spice")
    if spice:
        foods = [f for f in foods if spice.lower() in f.get("spice_level","").lower()]
    return _ok({"state_id": state_id, "total": len(foods), "foods": foods})


@states_bp.route("/<state_id>/monuments")
def state_monuments(state_id: str):
    ml = current_app.ml
    if state_id not in ml.states_data:
        return _404("State")
    monuments = [m for m in ml.monuments_data.values() if m.get("state_id") == state_id]
    # Filter by UNESCO
    if request.args.get("unesco") == "true":
        monuments = [m for m in monuments if m.get("unesco")]
    # Filter by VR available
    if request.args.get("vr") == "true":
        monuments = [m for m in monuments if m.get("vr_available")]
    return _ok({"state_id": state_id, "total": len(monuments), "monuments": monuments})


@states_bp.route("/<state_id>/festivals")
def state_festivals(state_id: str):
    ml = current_app.ml
    if state_id not in ml.states_data:
        return _404("State")
    festivals = [f for f in ml.festivals_data.values() if f.get("state_id") == state_id]
    # Filter by month
    month = request.args.get("month")
    if month:
        festivals = [f for f in festivals if month.lower() in f.get("month","").lower()]
    return _ok({"state_id": state_id, "total": len(festivals), "festivals": festivals})


@states_bp.route("/<state_id>/tourist")
def state_tourist(state_id: str):
    ml = current_app.ml
    if state_id not in ml.states_data:
        return _404("State")
    places = [t for t in ml.tourist_data.values() if t.get("state_id") == state_id]
    # Filter by type
    place_type = request.args.get("type")
    if place_type:
        places = [p for p in places if place_type.lower() in p.get("type","").lower()]
    return _ok({"state_id": state_id, "total": len(places), "tourist_places": places})


# ── State recommendations ─────────────────────────────────────────────────────
@states_bp.route("/<state_id>/recommend")
def state_recommendations(state_id: str):
    ml = current_app.ml
    if state_id not in ml.states_data:
        return _404("State")
    recs = rec_svc.for_state(state_id, ml)
    return _ok({"state_id": state_id, **recs})


# ── Individual item detail endpoints ─────────────────────────────────────────
@states_bp.route("/food/<food_id>")
def food_detail(food_id: str):
    ml   = current_app.ml
    food = ds.get_food_detail(food_id, ml)
    if not food:
        return _404("Food item")
    similar = rec_svc.similar_foods(food_id, ml, top_n=4)
    return _ok({**food, "similar": similar})


@states_bp.route("/monument/<monument_id>")
def monument_detail(monument_id: str):
    ml  = current_app.ml
    mon = ds.get_monument_detail(monument_id, ml)
    if not mon:
        return _404("Monument")
    similar = rec_svc.similar_monuments(monument_id, ml, top_n=4)
    return _ok({**mon, "similar": similar})


@states_bp.route("/festival/<festival_id>")
def festival_detail(festival_id: str):
    ml  = current_app.ml
    fv  = ds.get_festival_detail(festival_id, ml)
    if not fv:
        return _404("Festival")
    return _ok(fv)


@states_bp.route("/tourist/<place_id>")
def tourist_detail(place_id: str):
    ml    = current_app.ml
    place = ds.get_tourist_detail(place_id, ml)
    if not place:
        return _404("Tourist place")
    similar = rec_svc.similar_tourist_places(place_id, ml, top_n=4)
    return _ok({**place, "similar": similar})
