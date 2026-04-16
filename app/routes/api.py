"""
BharatVerse — app/routes/api.py
General REST API endpoints.

GET  /api/search?q=<query>
GET  /api/trending
GET  /api/recommend/interest?tag=<interest>
GET  /api/recommend/personalized
POST /api/sentiment
POST /api/review
GET  /api/health
"""

from flask import Blueprint, jsonify, request, current_app
from app.services import (data_service, recommendation_service as rec_svc,
                           sentiment_service as sent_svc)
from app.constants import VALID_INTERESTS

api_bp = Blueprint("api", __name__)


def _ok(data, status=200):
    return jsonify({"success": True,  "data": data}), status

def _err(msg, status=400):
    return jsonify({"success": False, "error": msg}), status


# ── Health check ──────────────────────────────────────────────────────────────
@api_bp.route("/health")
def health():
    ml = current_app.ml
    return _ok({
        "status":   "ok",
        "models": {
            "sentiment":    ml.sentiment_ready,
            "recommender":  ml.recommender_ready,
            "rag":          ml.rag_ready,
        },
        "data": {
            "states":    len(ml.states_data    or {}),
            "foods":     len(ml.foods_data     or {}),
            "monuments": len(ml.monuments_data or {}),
            "festivals": len(ml.festivals_data or {}),
        }
    })


# ── Search ─────────────────────────────────────────────────────────────────────
@api_bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return _err("Query parameter 'q' is required")
    if len(q) < 2:
        return _err("Query too short (min 2 characters)")
    limit  = min(int(request.args.get("limit", 10)), 50)
    result = data_service.search(q, current_app.ml, limit=limit)
    return _ok(result)


# ── Trending ───────────────────────────────────────────────────────────────────
@api_bp.route("/trending")
def trending():
    top_n  = min(int(request.args.get("n", 8)), 20)
    result = rec_svc.trending(current_app.ml, top_n=top_n)
    return _ok(result)


# ── Interest-based recommendation ─────────────────────────────────────────────
@api_bp.route("/recommend/interest")
def recommend_by_interest():
    tag = request.args.get("tag", "").lower().strip()
    if tag not in VALID_INTERESTS:
        return _err(f"Invalid tag. Choose from: {VALID_INTERESTS}")
    result = rec_svc.by_interest(tag, current_app.ml)
    return _ok(result)


# ── Personalized recommendation ────────────────────────────────────────────────
@api_bp.route("/recommend/personalized", methods=["POST"])
def recommend_personalized():
    body           = request.get_json(silent=True) or {}
    user_interests = body.get("interests", [])
    viewed_states  = body.get("viewed_states", [])
    top_n          = min(int(body.get("top_n", 5)), 10)

    if not isinstance(user_interests, list):
        return _err("'interests' must be a list")

    result = rec_svc.personalized(user_interests, viewed_states, current_app.ml, top_n=top_n)
    return _ok(result)


# ── Similar items ──────────────────────────────────────────────────────────────
@api_bp.route("/recommend/similar")
def recommend_similar():
    entity_type = request.args.get("type", "").lower()
    entity_id   = request.args.get("id",   "").lower().strip()
    top_n       = min(int(request.args.get("n", 4)), 10)
    ml          = current_app.ml

    if not entity_type or not entity_id:
        return _err("Both 'type' and 'id' query params are required")

    dispatch = {
        "state":          lambda: rec_svc.similar_states(entity_id, ml, top_n),
        "food":           lambda: rec_svc.similar_foods(entity_id, ml, top_n),
        "monument":       lambda: rec_svc.similar_monuments(entity_id, ml, top_n),
        "tourist_place":  lambda: rec_svc.similar_tourist_places(entity_id, ml, top_n),
    }
    fn = dispatch.get(entity_type)
    if not fn:
        return _err(f"Invalid type. Choose from: {list(dispatch.keys())}")

    return _ok({"entity_type": entity_type, "entity_id": entity_id, "similar": fn()})


# ── Sentiment analysis ────────────────────────────────────────────────────────
@api_bp.route("/sentiment", methods=["POST"])
def analyze_sentiment():
    body = request.get_json(silent=True) or {}
    text = body.get("text", "").strip()

    if not text:
        return _err("'text' field is required")
    if len(text) > 5000:
        return _err("Text too long (max 5000 characters)")

    result = sent_svc.analyze(text, current_app.ml)
    return _ok(result)


# ── Batch sentiment ───────────────────────────────────────────────────────────
@api_bp.route("/sentiment/batch", methods=["POST"])
def batch_sentiment():
    body    = request.get_json(silent=True) or {}
    reviews = body.get("reviews", [])

    if not isinstance(reviews, list) or len(reviews) == 0:
        return _err("'reviews' must be a non-empty list")
    if len(reviews) > 100:
        return _err("Max 100 reviews per batch")

    result = sent_svc.batch_analyze(reviews, current_app.ml)
    return _ok(result)


# ── Submit review ─────────────────────────────────────────────────────────────
@api_bp.route("/review", methods=["POST"])
def submit_review():
    """
    Accept a user review, run sentiment analysis, return the enriched review.
    In Phase 5, this also saves to MongoDB.
    """
    body = request.get_json(silent=True) or {}
    required = ["entity_id", "entity_type", "review_text", "rating"]
    for field in required:
        if field not in body:
            return _err(f"Missing required field: '{field}'")

    rating = int(body["rating"])
    if not (1 <= rating <= 5):
        return _err("Rating must be between 1 and 5")

    sentiment = sent_svc.analyze(body["review_text"], current_app.ml)

    review_doc = {
        "entity_id":    body["entity_id"],
        "entity_type":  body["entity_type"],
        "review_text":  body["review_text"],
        "rating":       rating,
        "sentiment":    sentiment,
        "reviewer_name": body.get("reviewer_name", "Anonymous"),
        "status":       "saved"
    }
    # TODO Phase 5: save to MongoDB
    return _ok(review_doc, status=201)


# ── Public entity reviews ─────────────────────────────────────────────────────
@api_bp.route("/reviews")
def entity_reviews():
    """Return community reviews for a given entity (public, no auth required)."""
    entity_id   = request.args.get("entity_id", "").strip()
    entity_type = request.args.get("entity_type", "").strip()
    if not entity_id or not entity_type:
        return _err("entity_id and entity_type are required")
    from app.services import user_db as db
    reviews = db.get_entity_reviews(entity_id, entity_type)
    return _ok({"reviews": reviews, "count": len(reviews)})


# ── Suggest (autocomplete) ────────────────────────────────────────────────────
@api_bp.route("/suggest")
def suggest():
    """Autocomplete suggestions for the search bar."""
    q  = request.args.get("q", "").lower().strip()
    if len(q) < 2:
        return _ok([])

    ml   = current_app.ml
    hits = []

    for s in ml.states_data.values():
        if q in s["name"].lower():
            hits.append({"label": s["name"], "type": "state", "id": s["id"]})

    for f in ml.foods_data.values():
        if q in f["name"].lower():
            hits.append({"label": f["name"], "type": "food",
                         "id": f["id"], "state": f.get("state_id","")})

    for m in ml.monuments_data.values():
        if q in m["name"].lower():
            hits.append({"label": m["name"], "type": "monument",
                         "id": m["id"], "state": m.get("state_id","")})

    return _ok(hits[:12])


# CDN domains that browsers can fetch directly (no hotlinking block)
_DIRECT_DOMAINS = (
    "upload.wikimedia.org",
    "commons.wikimedia.org",
    "upload.wikipedia.org",
    "i.imgur.com",
    "images.unsplash.com",
    "cdn.pixabay.com",
    "live.staticflickr.com",
    "farm",   # Flickr farm CDN
)


@api_bp.route("/img")
def image_proxy():
    """
    Smart image loader:
    - CDN / open-access domains  → 302 redirect (browser fetches directly, no rate-limit risk)
    - Everything else            → server-side proxy (bypasses hotlinking protection)

    Usage: /api/img?url=https://example.com/photo.jpg
    """
    import urllib.request
    from flask import Response, redirect
    from urllib.parse import urlparse

    url = request.args.get("url", "").strip()
    if not url or not url.startswith("http"):
        return Response(status=400)

    # For open CDNs the browser can access directly — just redirect
    host = urlparse(url).netloc
    if any(d in host for d in _DIRECT_DOMAINS):
        return redirect(url, code=302)

    # For everything else, proxy server-side to bypass hotlinking headers
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                ),
                "Accept":  "image/webp,image/apng,image/*,*/*;q=0.8",
                "Referer": url,
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            content_type = resp.headers.get("Content-Type", "image/jpeg")
            if not content_type.startswith("image/"):
                return Response(status=415)
            data = resp.read(10 * 1024 * 1024)   # max 10 MB

        return Response(
            data,
            status=200,
            headers={
                "Content-Type":          content_type,
                "Cache-Control":         "public, max-age=86400",
                "X-Content-Type-Options":"nosniff",
            },
        )
    except Exception:
        return Response(status=502)
