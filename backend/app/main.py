import json
import os
import re
import shutil
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .db import fetch_all, log_handoff, log_message

load_dotenv()

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/chatbot")

_STOPWORDS = {
    "a", "an", "and", "are", "can", "do", "does", "for", "how", "i", "in",
    "is", "it", "me", "my", "of", "on", "or", "the", "to", "what", "when",
    "where", "which", "who", "you", "your",
}

app = FastAPI(title="Support Chatbot API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 4


def _use_mock_rag() -> bool:
    return os.getenv("USE_MOCK_RAG", "true").lower() == "true"


def _use_mock_n8n() -> bool:
    return os.getenv("USE_MOCK_N8N", "true").lower() == "true"


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - _STOPWORDS


def fallback_search(query: str, top_k: int = 4) -> list[dict]:
    """Keyword fallback over knowledge_base/fallback_chunks.json when RAG DB is mocked."""
    path = os.path.join("knowledge_base", "fallback_chunks.json")
    if not os.path.exists(path):
        return [
            {
                "document": "mock_faq.pdf",
                "chunk_index": 0,
                "content": "MOCK: sample policy text.",
                "score": 0.9,
            }
        ]
    with open(path, encoding="utf-8") as f:
        chunks = json.load(f)
    q_words = _tokenize(query)
    if not q_words:
        return []
    scored = []
    for chunk in chunks:
        c_words = _tokenize(chunk["content"])
        overlap = len(q_words & c_words)
        if overlap > 0:
            score = round(min(0.95, 0.85 * (overlap / len(q_words))), 4)
            scored.append({**chunk, "score": score})
    scored.sort(key=lambda c: c["score"], reverse=True)
    return scored[:top_k]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/rag/search")
def rag_search(req: SearchRequest):
    if _use_mock_rag():
        chunks = fallback_search(req.query, req.top_k)
    else:
        from rag.retrieve import search
        chunks = search(req.query, req.top_k)
    return {"query": req.query, "chunks": chunks}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=422, detail="message is empty")

    log_message(req.session_id, "user", req.message)

    if _use_mock_n8n():
        data = {
            "answer": "(mock) Backend is connected. n8n is not used yet.",
            "sources": [],
            "handoff": False,
        }
    else:
        webhook_url = os.getenv("N8N_WEBHOOK_URL", N8N_WEBHOOK_URL)
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                r = await client.post(
                    webhook_url,
                    json={"session_id": req.session_id, "message": req.message},
                )
            r.raise_for_status()
            data = r.json()
        except (httpx.HTTPError, ValueError):
            raise HTTPException(status_code=502, detail="n8n unavailable")

    answer = data.get("answer", "")
    sources = data.get("sources", [])
    handoff = bool(data.get("handoff", False))

    log_message(req.session_id, "assistant", answer, sources)
    if handoff:
        log_handoff(req.session_id, req.message)

    return {
        "session_id": req.session_id,
        "answer": answer,
        "sources": sources,
        "handoff": handoff,
    }


@app.get("/api/documents")
def list_documents():
    return fetch_all(
        "SELECT id, filename, status, uploaded_at FROM documents ORDER BY id DESC"
    )


@app.post("/api/documents/upload")
def upload_document(file: UploadFile = File(...)):
    filename = os.path.basename(file.filename or "")
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Only PDF files are supported")

    os.makedirs("uploads", exist_ok=True)
    path = os.path.join("uploads", filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    if _use_mock_rag():
        return {"document_id": 0, "filename": filename, "chunks": 0, "status": "mock"}

    from rag.ingest import ingest_pdf
    try:
        return ingest_pdf(path, filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingest failed: {exc}")


@app.get("/api/admin/messages")
def admin_messages(limit: int = 50):
    return fetch_all(
        "SELECT id, session_id, role, content, created_at FROM messages ORDER BY id DESC LIMIT %s",
        (limit,),
    )


@app.get("/api/admin/handoffs")
def admin_handoffs():
    return fetch_all(
        "SELECT id, session_id, question, status, created_at FROM handoffs ORDER BY id DESC"
    )
