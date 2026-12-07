# RAG package

## What this package does

- `rag.ingest.ingest_pdf(path, filename)` reads a text PDF, chunks it, embeds chunks with OpenAI `text-embedding-3-small` (1536 dims), and stores them in PostgreSQL + pgvector.
- `rag.retrieve.search(query, top_k)` embeds the question and returns the most similar chunks.

## Contract

```python
# rag/retrieve.py
def search(query: str, top_k: int = 4) -> list[dict]:
    # returns [{"document": str, "chunk_index": int, "content": str, "score": float}], best first

# rag/ingest.py
def ingest_pdf(path: str, filename: str) -> dict:
    # returns {"document_id": int, "filename": str, "chunks": int, "status": "ready"}
```

## Setup

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r backend\requirements.txt
copy .env.example .env
```

Set `OPENAI_API_KEY` and `DATABASE_URL` in `.env`.

## Ingest the demo PDF

```bat
python -m rag.ingest knowledge_base\acme_faq.pdf
```

## Test retrieval

```bat
python -m rag.retrieve "What is your return policy?" --top-k 4
```

## Recommended threshold

`RAG_MIN_SCORE=0.25`

This is a conservative starter value for cosine-similarity (`1 - cosine_distance`) on `text-embedding-3-small`. Person 2 should use it in the IF node and adjust after running `knowledge_base/demo_questions.md`.

## Fallback

If the DB is unavailable during demo, the backend can serve `knowledge_base/fallback_chunks.json` in mock mode.
