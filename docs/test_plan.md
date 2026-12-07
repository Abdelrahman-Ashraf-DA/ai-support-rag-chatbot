# End-to-End Test Plan (8 Scenarios)

| # | Question / Scenario | Expected | Actual | PASS/FAIL | Owner |
|---|---|---|---|---|---|
| 1 | What is your return policy? | Answer mentions 30 days, $7.95 fee (or free for defective), 5–7 business days + `acme_faq.pdf` source | _pending_ | _pending_ | P1/P2 |
| 2 | How much does shipping cost and how long does it take? | Answer mentions $6.99 Standard (4–6 days, free >= $75) and $18.99 Express (1–2 days) + source | _pending_ | _pending_ | P1/P2 |
| 3 | What payment methods do you accept? | Visa, Mastercard, Amex, PayPal, Apple Pay, ACME Gift Cards (no COD/crypto) + source | _pending_ | _pending_ | P1/P2 |
| 4 | How can I track my order? | Email tracking link within 24 hours + `acme-example.com/track` + source | _pending_ | _pending_ | P1/P2 |
| 5 | What does your product warranty cover? | 12-month limited warranty covering defects, not accidental/water damage + source | _pending_ | _pending_ | P1/P2 |
| 6 | Do you have a physical retail store in Cairo or Alexandria? | `handoff: true`, human transfer notice (out-of-scope) | _pending_ | _pending_ | P2 |
| 7 | I want to speak to a human support agent. | `handoff: true`, logged in `handoffs` table | _pending_ | _pending_ | P2/P3 |
| 8 | n8n webhook down / unreachable | FastAPI returns HTTP `502`, frontend shows friendly error | _pending_ | _pending_ | P3/P4 |
