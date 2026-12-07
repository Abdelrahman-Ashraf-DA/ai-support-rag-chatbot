# End-to-End Test Results

> Record actual results only after running `tests/smoke_test.py` and the 8 scenarios in `docs/test_plan.md` against the live system.

- `tests/smoke_test.py` (mock mode, `USE_MOCK_RAG=true`, `USE_MOCK_N8N=true`, `LOG_TO_DB=false` auto): **PASS** (`health`, `rag/search shape`, `chat shape`, `empty message 422`, `documents list`, `admin messages`, `admin handoffs`), plus `shipping cost` fallback top score `0.425` and `Cairo Alexandria retail store` fallback top score `0.2125` (< `RAG_MIN_SCORE=0.30`), and non-PDF upload `422`.
- Live E2E with n8n Cloud + OpenAI + PostgreSQL/pgvector: _pending_ (requires `OPENAI_API_KEY`, `DATABASE_URL`, n8n Cloud workflow import, and public tunnel URL to FastAPI).
