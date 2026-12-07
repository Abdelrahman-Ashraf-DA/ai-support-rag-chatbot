# Integration Log

| Time | What was tested | Result | Bug owner | Notes |
|---|---|---|---|---|
| 2026-12-07 14:44 | n8n Cloud `POST /webhook/chatbot-demo` | PASS (HTTP 200) | P2 | Published and responding on `depii2026.app.n8n.cloud` |
| 2026-12-07 14:49 | `tests/e2e_test.py` (8 scenarios) | FAIL on S7 (`handoff=False`) | P2/P3 | `"I want to talk to a human"` matched chunk 4 (`contactIntent`) and skipped handoff |
| 2026-12-07 14:51 | `tests/e2e_test.py` after fixing `n8n/workflow-cloud-chat-demo.json` & `backend/app/n8n_client.py` | PASS (all 8 scenarios + smoke test) | P2/P3 | Verified live FastAPI -> n8n Cloud (`chatbot-demo`) end-to-end |
