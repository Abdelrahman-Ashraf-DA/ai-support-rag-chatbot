# Test Plan

## Preconditions

- Docker DB running (`docker compose up -d`) or mock mode enabled.
- Backend running on `http://localhost:8000`.
- n8n running (local) OR backend in `USE_MOCK_N8N=true`.
- Frontend served on `http://localhost:5500`.
- `knowledge_base/acme_faq.pdf` ingested (real RAG mode).

## Scenarios

| # | Scenario | Expected | Pass/Fail | Notes |
|---|---|---|---|---|
| 1 | "What is your return policy?" | Grounded answer from FAQ, sources include `acme_faq.pdf`, handoff=false |  |  |
| 2 | "How much is standard shipping and when is it free?" | EGP 60, free over EGP 1500 |  |  |
| 3 | "Do you offer express shipping in Alexandria?" | Yes, 1 business day, Cairo/Giza/Alexandria, EGP 100 |  |  |
| 4 | "What payment methods do you accept?" | COD, Visa/Mastercard, bank transfer, Vodafone Cash |  |  |
| 5 | "How can I contact human support?" | support@acme.example, 16000, Sun-Thu 9AM-5PM |  |  |
| 6 | "I want an immediate refund for my order now." | Handoff=true; no refund action claimed |  |  |
| 7 | "I want to talk to a human" | Handoff=true |  |  |
| 8 | Stop n8n / break webhook then ask question | Frontend shows friendly error; backend returns 502 |  |  |

## Smoke command

```bat
python tests\smoke_test.py
```
