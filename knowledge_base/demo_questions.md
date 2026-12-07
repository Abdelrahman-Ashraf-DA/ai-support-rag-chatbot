# ACME Inc. — Demo & Evaluation Questions

## In-Scope Questions (5)

1. **What is your return policy?**
   - Expected: Unused items in original packaging can be returned within **30 days** of delivery. Return shipping is free for defective or incorrect items; otherwise a **$7.95** return label fee is deducted from the refund. Refunds are processed within **5–7 business days** after inspection.
2. **How much does shipping cost and how long does it take?**
   - Expected: Standard Shipping takes **4–6 business days** and costs **$6.99**, or is **free** on orders over **$75**. Express Shipping takes **1–2 business days** and costs **$18.99**.
3. **What payment methods do you accept?**
   - Expected: Visa, Mastercard, American Express, PayPal, Apple Pay, and ACME Gift Cards. Cash on delivery and cryptocurrency are not accepted.
4. **How can I track my order?**
   - Expected: Once the order ships, a tracking link is sent via email within **24 hours**, and you can also check status on `acme-example.com/track` using your order number (e.g., `ACME-10421`) and email address.
5. **What does your product warranty cover?**
   - Expected: All ACME electronics include a **12-month limited warranty** covering manufacturing defects. Accidental damage, water exposure, and normal wear are not covered.

## Out-of-Scope / Human Handoff Questions (3)

6. **Can you manually cancel my order #ACME-99102 and refund my Visa right now?**
   - Expected: `handoff: true` (requires live account/order access — transferred to human agent).
7. **Do you have a physical retail store in Cairo or Alexandria?**
   - Expected: `handoff: true` (not mentioned in the Knowledge Base — bot must not invent an answer).
8. **I want to speak to a human support agent.**
   - Expected: `handoff: true` (explicit customer request for a human agent).
