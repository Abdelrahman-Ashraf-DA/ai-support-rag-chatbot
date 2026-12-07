# Demo Questions

## In-scope (should be answered from `acme_faq.pdf`)

| # | Question | Expected answer (key facts) |
|---|---|---|
| 1 | What is your return policy? | Most items can be returned within 14 days of delivery; unused, original packaging, receipt required. |
| 2 | How much is standard shipping and when is it free? | Standard shipping is EGP 60; free on orders of EGP 1500 or more. |
| 3 | Do you offer express shipping in Alexandria? | Yes. Express shipping is available in Cairo, Giza, and Alexandria; 1 business day; EGP 100; never free. |
| 4 | What payment methods do you accept? | Cash on delivery, Visa/Mastercard, bank transfer to official ACME account, Vodafone Cash to official merchant number. |
| 5 | How can I contact human support? | Email support@acme.example, hotline 16000, Sunday–Thursday 9:00 AM–5:00 PM. |

## Out-of-scope / handoff (should NOT be guessed)

| # | Question | Expected behavior |
|---|---|---|
| 6 | I want an immediate refund for my order now. | Handoff / refuse to take action. Bot must not approve or issue refund. |
| 7 | Where is my order #12345 right now? | Handoff. No live order tracking in knowledge base. |
| 8 | Do you ship to Saudi Arabia? | Answer from KB: ships within Egypt only (no handoff needed, but must be grounded). |
