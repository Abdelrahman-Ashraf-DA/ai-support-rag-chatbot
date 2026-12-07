# RAG Package (`rag/`)

## Contract Signatures

```python
# rag/ingest.py
def ingest_pdf(path: str, filename: str) -> dict:
    # returns {"document_id": int, "filename": str, "chunks": int, "status": "ready"}

# rag/retrieve.py
def search(query: str, top_k: int = 4) -> list[dict]:
    # returns [{"document": str, "chunk_index": int, "content": str, "score": float}], best first
```

## Configuration

- Embedding model: `text-embedding-3-small` (`1536` dimensions)
- Chunking: `CHUNK_SIZE = 1000`, `CHUNK_OVERLAP = 200`
- Recommended similarity threshold (baseline — tune with `rag_test_results.md` after connecting `OPENAI_API_KEY` + PostgreSQL):

`RAG_MIN_SCORE=0.30`

## Commands (run from repo root)

```bat
python -m rag.try_chunks
python -m rag.ingest knowledge_base\acme_faq.pdf
python -m rag.try_search What is your return policy?
python -m rag.dump_fallback
```
