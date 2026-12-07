from __future__ import annotations

from typing import Any

import requests

from .config import N8N_WEBHOOK_URL, RAG_MIN_SCORE, USE_MOCK_N8N
from .rag_client import search as search_chunks

HANDOFF_MESSAGE = (
    "I can help with ACME store questions from our knowledge base. "
    "For this request, I need to connect you with a human support agent. "
    "Please contact support@acme.example or call 16000 (Sun-Thu, 9:00 AM-5:00 PM)."
)


def _should_handoff(message: str, chunks: list[dict[str, Any]]) -> bool:
    text = (message or "").lower()
    handoff_keywords = [
        "human", "agent", "person", "representative", "refund now", "cancel my order",
        "talk to someone", "support agent", "complaint",
    ]
    if any(keyword in text for keyword in handoff_keywords):
        return True
    if not chunks:
        return True
    top_score = float(chunks[0].get("score", 0.0))
    return top_score < RAG_MIN_SCORE


def _mock_answer(message: str) -> dict[str, Any]:
    chunks = search_chunks(message, top_k=4)
    handoff = _should_handoff(message, chunks)
    if handoff:
        return {"answer": HANDOFF_MESSAGE, "sources": chunks[:2], "handoff": True}

    top = chunks[:3]
    bullets = []
    for chunk in top:
        content = " ".join(str(chunk.get("content", "")).split())
        bullets.append(content[:220].rstrip() + ("..." if len(content) > 220 else ""))
    answer = "Based on ACME's knowledge base: " + " ".join(bullets)
    sources = [
        {
            "document": c.get("document", "acme_faq.pdf"),
            "chunk_index": int(c.get("chunk_index", 0)),
            "score": float(c.get("score", 0.0)),
        }
        for c in top
    ]
    return {"answer": answer, "sources": sources, "handoff": False}


def ask_n8n(session_id: str, message: str) -> dict[str, Any]:
    if USE_MOCK_N8N:
        return _mock_answer(message)

    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json={"session_id": session_id, "message": message},
            timeout=60,
        )
    except requests.RequestException as exc:
        raise RuntimeError(f"n8n unavailable: {exc}") from exc

    if response.status_code >= 400:
        raise RuntimeError(f"n8n unavailable: HTTP {response.status_code}")

    data = response.json()
    explicit_handoff_phrases = (
        "talk to a human",
        "speak to a human",
        "speak with a human",
        "speak to someone",
        "talk to someone",
        "transfer me",
    )
    msg_lower = (message or "").lower()
    handoff = bool(data.get("handoff", False)) or any(
        phrase in msg_lower for phrase in explicit_handoff_phrases
    )
    # Normalize to the contract.
    return {
        "answer": str(data.get("answer", "")),
        "sources": data.get("sources", []) or [],
        "handoff": handoff,
    }
