# Test Results

| Date | Environment | Scenario | Result | Evidence |
|---|---|---|---|---|
| 2026-12-07 | FastAPI (`:8000`) + n8n Cloud (`depii2026.app.n8n.cloud/webhook/chatbot-demo`) | `tests/smoke_test.py` (`health`, `rag/search`, `chat`, `documents`, `admin/messages`, `admin/handoffs`) | PASS | `tests/e2e_test.py` exit 0 |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S1: Return policy (`handoff=False`) | PASS | Returns 14 days, EGP 40 fee, 5–10 business days |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S2: Standard shipping & free threshold (`handoff=False`) | PASS | Returns EGP 60, free >= EGP 1500 |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S3: Express shipping Alexandria (`handoff=False`) | PASS | Returns Cairo, Giza, Alexandria, 1 business day, EGP 100 |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S4: Payment methods (`handoff=False`) | PASS | Returns COD, Visa/Mastercard, bank transfer, Vodafone Cash |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S5: Contact human support (`handoff=False`) | PASS | Returns `support@acme.example`, `16000`, Sun–Thu 9AM–5PM |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S6: Immediate refund request (`handoff=True`) | PASS | Handoff triggered without claiming refund action |
| 2026-12-07 | FastAPI + n8n Cloud (`chatbot-demo`) | S7: "I want to talk to a human" (`handoff=True`) | PASS | Handoff triggered via explicit-handoff guard |
| 2026-12-07 | FastAPI (`:8001`) + broken n8n webhook URL | S8: n8n unreachable (`502`) | PASS | HTTP `502` `{"detail":"n8n unavailable"}` |
