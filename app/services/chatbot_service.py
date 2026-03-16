"""
BharatVerse — app/services/chatbot_service.py
RAG pipeline: embed query → FAISS search → build prompt → LLM response.
Supports: Groq (default, free), OpenAI, Gemini, or local keyword fallback.
"""

import os, json, re
import numpy as np
from flask import current_app


# ── Embedding (lazy load) ─────────────────────────────────────────────────────
_embed_model = None

def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _embed_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        except Exception:
            pass
    return _embed_model


# ── FAISS retrieval ───────────────────────────────────────────────────────────

def _retrieve_chunks(query: str, ml, top_k: int = 5) -> list:
    """Return top-K relevant text chunks for the query."""
    model = _get_embed_model()
    if model is None or ml.faiss_index is None or ml.corpus_chunks is None:
        return _keyword_fallback(query, ml)

    q_emb = model.encode([query], normalize_embeddings=True).astype(np.float32)
    distances, indices = ml.faiss_index.search(q_emb, k=top_k)

    chunks = []
    for i, idx in enumerate(indices[0]):
        if 0 <= idx < len(ml.corpus_chunks):
            meta  = ml.rag_metadata[idx] if ml.rag_metadata else {}
            chunks.append({
                "text":   ml.corpus_chunks[idx],
                "score":  round(float(distances[0][i]), 4),
                "source": meta.get("name", ""),
                "type":   meta.get("type", ""),
            })
    return chunks


def _keyword_fallback(query: str, ml) -> list:
    """Simple keyword search when FAISS/embeddings are unavailable."""
    q_lower = query.lower()
    chunks  = []

    # Check states
    for sid, state in (ml.states_data or {}).items():
        if state["name"].lower() in q_lower or sid.replace("_"," ") in q_lower:
            desc = state.get("description", "")
            chunks.append({
                "text":   f"{state['name']}: {desc[:400]}",
                "score":  0.9,
                "source": state["name"],
                "type":   "state",
            })

    # Check foods
    for fid, food in (ml.foods_data or {}).items():
        if food["name"].lower() in q_lower:
            desc = food.get("description", "")
            chunks.append({
                "text":   f"{food['name']} ({food.get('state_id','').replace('_',' ').title()}): {desc[:300]}",
                "score":  0.85,
                "source": food["name"],
                "type":   "food",
            })

    # Check monuments
    for mid, mon in (ml.monuments_data or {}).items():
        if mon["name"].lower() in q_lower or any(w in q_lower for w in mon["name"].lower().split()):
            desc = mon.get("description", "")
            chunks.append({
                "text":   f"{mon['name']} ({mon.get('city','')}, {mon.get('state_id','').replace('_',' ').title()}): {desc[:300]}",
                "score":  0.8,
                "source": mon["name"],
                "type":   "monument",
            })

    if not chunks:
        chunks.append({
            "text":   "India is a country with 28 states and 8 union territories, rich in culture, heritage, food, and nature.",
            "score":  0.3,
            "source": "general",
            "type":   "faq",
        })

    return sorted(chunks, key=lambda x: x["score"], reverse=True)[:5]


# ── Prompt builder ────────────────────────────────────────────────────────────

def _build_prompt(query: str, chunks: list, state_context: str = "") -> str:
    context_text = "\n\n".join(
        f"[Source: {c['source']} | Type: {c['type']}]\n{c['text'][:400]}"
        for c in chunks
    )

    state_hint = f"\nThe user is currently browsing the {state_context} page." if state_context else ""

    system = (
        "You are BharatVerse AI — a knowledgeable, warm, and enthusiastic guide to India's "
        "culture, heritage, food, festivals, and travel. You have deep knowledge about all "
        "Indian states, their traditions, monuments, cuisine, and festivals.\n"
        "Answer based on the provided context. Be conversational, specific, and helpful. "
        "If recommending places or food, mention 2-3 specific examples with brief details. "
        "Keep responses concise (3-5 sentences max unless asked for more). "
        "Always be culturally respectful and accurate."
    )

    user = (
        f"Context from BharatVerse knowledge base:\n{context_text}\n"
        f"{state_hint}\n\n"
        f"User question: {query}\n\n"
        f"Provide a helpful, accurate answer:"
    )

    return system, user


# ── LLM providers ─────────────────────────────────────────────────────────────

def _call_groq(system: str, user: str, config) -> str:
    try:
        import requests
        headers = {
            "Authorization": f"Bearer {config['GROQ_API_KEY']}",
            "Content-Type":  "application/json",
        }
        payload = {
            "model": config.get("LLM_MODEL", "llama3-8b-8192"),
            "messages": [
                {"role": "system",  "content": system},
                {"role": "user",    "content": user},
            ],
            "max_tokens":  config.get("MAX_TOKENS", 512),
            "temperature": 0.7,
        }
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                          headers=headers, json=payload, timeout=15)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}")


def _call_openai(system: str, user: str, config) -> str:
    try:
        import openai
        openai.api_key = config["OPENAI_API_KEY"]
        r = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
            max_tokens=config.get("MAX_TOKENS", 512),
        )
        return r.choices[0].message.content.strip()
    except Exception as e:
        raise RuntimeError(f"OpenAI API error: {e}")


def _call_gemini(system: str, user: str, config) -> str:
    try:
        import requests
        api_key = config["GEMINI_API_KEY"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": f"{system}\n\n{user}"}]}],
            "generationConfig": {"maxOutputTokens": config.get("MAX_TOKENS", 512)},
        }
        r = requests.post(url, json=payload, timeout=15)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        raise RuntimeError(f"Gemini API error: {e}")


def _local_response(chunks: list, query: str) -> str:
    """Deterministic fallback — builds an answer directly from retrieved chunks."""
    if not chunks:
        return ("I don't have specific information about that right now, "
                "but India has incredible diversity to explore!")
    top = chunks[0]
    text = top["text"]
    # Trim to 2 sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    answer = " ".join(sentences[:3])
    return answer[:500]


# ── Main entry point ──────────────────────────────────────────────────────────

def chat(query: str, ml, state_context: str = "",
         conversation_history: list = None) -> dict:
    """
    Full RAG chat pipeline.

    Args:
        query:                user message
        ml:                   app.ml (loaded models)
        state_context:        e.g. "Maharashtra" if user is on state page
        conversation_history: list of {"role": "user"|"assistant", "content": str}

    Returns:
        {
            "answer":   str,
            "sources":  [{name, type, score}],
            "provider": str,
        }
    """
    config   = current_app.config
    provider = config.get("LLM_PROVIDER", "local")

    chunks   = _retrieve_chunks(query, ml, top_k=config.get("RAG_TOP_K", 5))
    system, user_prompt = _build_prompt(query, chunks, state_context)

    answer   = None
    used_provider = provider

    # Try configured provider, fall back gracefully
    try:
        if provider == "groq" and config.get("GROQ_API_KEY"):
            answer = _call_groq(system, user_prompt, config)
        elif provider == "openai" and config.get("OPENAI_API_KEY"):
            answer = _call_openai(system, user_prompt, config)
        elif provider == "gemini" and config.get("GEMINI_API_KEY"):
            answer = _call_gemini(system, user_prompt, config)
    except Exception as e:
        used_provider = "local_fallback"

    if answer is None:
        answer        = _local_response(chunks, query)
        used_provider = "local_fallback"

    return {
        "answer":   answer,
        "sources":  [{"name": c["source"], "type": c["type"], "score": c["score"]}
                     for c in chunks[:3]],
        "provider": used_provider,
    }
