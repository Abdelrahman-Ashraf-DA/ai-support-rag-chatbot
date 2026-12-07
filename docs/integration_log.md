# Integration Log

| Time | Tested Component | Result | Issue Owner | Status |
|---|---|---|---|---|
| 2026-12-07 | `rag.try_chunks` + `rag.dump_fallback` on `knowledge_base/acme_faq.pdf` | PASS (4132 chars, 6 chunks generated) | P1 | Done |
| 2026-12-07 | FastAPI `uvicorn` + `tests/smoke_test.py` + fallback search + 422 checks (mock mode) | PASS (`health`, `rag/search`, `chat`, `empty message 422`, `documents`, `admin/messages`, `admin/handoffs`, `Non-PDF upload 422`) | P3/P5 | Done |
| 2026-12-07 | n8n Cloud (`depii2026.app.n8n.cloud`) workflow import & E2E | _pending_ | P2/P5 | Pending |
