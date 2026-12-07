from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import CORS_ORIGINS, USE_MOCK_N8N, USE_MOCK_RAG
from .db import db_available, fetch_all, log_handoff, log_message
from .n8n_client import ask_n8n
from .rag_client import search as rag_search

app = FastAPI(title="ACME Support Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class RagSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=4, ge=1, le=20)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/rag/search")
def api_rag_search(payload: RagSearchRequest) -> dict[str, Any]:
    chunks = rag_search(payload.query, payload.top_k)
    return {"query": payload.query, "chunks": chunks}


@app.post("/api/chat")
def api_chat(payload: ChatRequest) -> dict[str, Any]:
    session_id = payload.session_id.strip()
    message = payload.message.strip()

    try:
        result = ask_n8n(session_id=session_id, message=message)
    except Exception as exc:
        # Contract: 502 with detail "n8n unavailable"
        raise HTTPException(status_code=502, detail="n8n unavailable") from exc

    response = {
        "session_id": session_id,
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []) or [],
        "handoff": bool(result.get("handoff", False)),
    }

    # Best-effort logging. Do not break the chat response if DB is unavailable.
    if db_available():
        try:
            log_message(session_id, "user", message, [])
            log_message(session_id, "assistant", response["answer"], response["sources"])
            if response["handoff"]:
                log_handoff(session_id, message)
        except Exception:
            # Intentionally swallow logging errors after response is produced.
            pass

    return response


@app.get("/api/documents")
def list_documents() -> list[dict[str, Any]]:
    if not db_available():
        return []
    rows = fetch_all(
        """
        SELECT id, filename, status, uploaded_at
        FROM documents
        ORDER BY uploaded_at DESC, id DESC
        """
    )
    for row in rows:
        if row.get("uploaded_at") is not None:
            row["uploaded_at"] = row["uploaded_at"].isoformat()
    return rows


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict[str, Any]:
    filename = file.filename or "upload.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    uploads_dir = Path(__file__).resolve().parents[2] / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    dest = uploads_dir / filename
    content = await file.read()
    dest.write_bytes(content)

    if USE_MOCK_RAG:
        # In mock mode, return a fake-but-contract-shaped response.
        return {"document_id": 0, "filename": filename, "chunks": 0, "status": "ready"}

    from rag.ingest import ingest_pdf

    try:
        result = ingest_pdf(str(dest), filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"ingest failed: {exc}") from exc
    return result


@app.get("/api/admin/messages")
def admin_messages(limit: int = 50) -> list[dict[str, Any]]:
    if not db_available():
        return []
    limit = max(1, min(int(limit), 200))
    rows = fetch_all(
        """
        SELECT id, session_id, role, content, created_at
        FROM messages
        ORDER BY created_at DESC, id DESC
        LIMIT %s
        """,
        (limit,),
    )
    for row in rows:
        if row.get("created_at") is not None:
            row["created_at"] = row["created_at"].isoformat()
    return rows


@app.get("/api/admin/handoffs")
def admin_handoffs() -> list[dict[str, Any]]:
    if not db_available():
        return []
    rows = fetch_all(
        """
        SELECT id, session_id, question, status, created_at
        FROM handoffs
        ORDER BY created_at DESC, id DESC
        """
    )
    for row in rows:
        if row.get("created_at") is not None:
            row["created_at"] = row["created_at"].isoformat()
    return rows


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "service": "acme-support-chatbot-api",
        "health": "/health",
        "docs": "/docs",
        "mock_rag": USE_MOCK_RAG,
        "mock_n8n": USE_MOCK_N8N,
    }
