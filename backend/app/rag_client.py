from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import USE_MOCK_RAG

FALLBACK_PATH = Path(__file__).resolve().parents[2] / "knowledge_base" / "fallback_chunks.json"


def _load_fallback_chunks() -> list[dict[str, Any]]:
    if not FALLBACK_PATH.exists():
        return []
    return json.loads(FALLBACK_PATH.read_text(encoding="utf-8"))


def search(query: str, top_k: int = 4) -> list[dict[str, Any]]:
    """Return chunks in the contract shape.

    Real mode uses rag.retrieve.search (pgvector + OpenAI embeddings).
    Mock mode scores fallback chunks locally so the system works without DB/keys.
    """
    top_k = max(1, min(int(top_k or 4), 20))
    query = (query or "").strip()
    if not query:
        return []

    if not USE_MOCK_RAG:
        from rag.retrieve import search as real_search

        return real_search(query=query, top_k=top_k)

    chunks = _load_fallback_chunks()
    q = set(_tokens(query))
    scored: list[dict[str, Any]] = []
    for chunk in chunks:
        content = str(chunk.get("content", ""))
        c = set(_tokens(content))
        overlap = len(q & c) / len(q) if q else 0.0
        bonus = 0.15 if any(word in content.lower() for word in query.lower().split()[:3]) else 0.0
        score = round(min(0.99, overlap + bonus), 4)
        scored.append(
            {
                "document": chunk.get("document", "acme_faq.pdf"),
                "chunk_index": int(chunk.get("chunk_index", 0)),
                "content": content,
                "score": score,
            }
        )
    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:top_k]


def _tokens(text: str) -> list[str]:
    import re

    return [t for t in re.findall(r"[\w\u0600-\u06ff]+", text.lower()) if len(t) > 1]
