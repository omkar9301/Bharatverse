"""
BharatVerse — app/routes/chat.py
Chatbot API endpoints.
All routes prefixed with /api/chat

POST /api/chat/message     → main chat endpoint
GET  /api/chat/suggestions → context-aware prompt suggestions
"""

from flask import Blueprint, jsonify, request, current_app
from app.services import chatbot_service

chat_bp = Blueprint("chat", __name__)


def _ok(data):
    return jsonify({"success": True, "data": data})

def _err(msg, status=400):
    return jsonify({"success": False, "error": msg}), status


@chat_bp.route("/message", methods=["POST"])
def message():
    body = request.get_json(silent=True) or {}
    query = body.get("message", body.get("query", "")).strip()

    if not query:
        return _err("'message' field is required")
    if len(query) > 1000:
        return _err("Message too long (max 1000 characters)")

    state_context = body.get("state_context", "")
    history       = body.get("history", [])     # [{role, content}, ...]
    ml            = current_app.ml

    result = chatbot_service.chat(
        query=query,
        ml=ml,
        state_context=state_context,
        conversation_history=history,
    )
    return _ok(result)


@chat_bp.route("/suggestions")
def suggestions():
    """
    Return context-aware quick reply suggestions.
    ?state=maharashtra  →  Maharashtra-specific prompts
    ?page=home          →  Generic homepage prompts
    """
    state = request.args.get("state", "").strip()
    page  = request.args.get("page", "home").strip()
    ml    = current_app.ml

    if state and state in ml.states_data:
        s     = ml.states_data[state]
        name  = s["name"]
        foods = [f["name"] for f in ml.foods_data.values()
                 if f.get("state_id") == state][:2]
        mons  = [m["name"] for m in ml.monuments_data.values()
                 if m.get("state_id") == state][:2]

        prompts = [f"What is the best food in {name}?"]
        if foods:
            prompts.append(f"Tell me about {foods[0]}")
        if mons:
            prompts.append(f"What is the history of {mons[0]}?")
        prompts += [
            f"Best time to visit {name}?",
            f"What are the top festivals in {name}?",
            f"Hidden gems in {name}?",
        ]
    else:
        prompts = [
            "Which state has the best food in India?",
            "Top 5 must-visit monuments in India",
            "Best time to visit Kerala backwaters",
            "Tell me about Rajasthan's forts",
            "What is special about the Hornbill Festival?",
            "Which Indian state is best for adventure travel?",
        ]

    return _ok({"suggestions": prompts[:6]})
