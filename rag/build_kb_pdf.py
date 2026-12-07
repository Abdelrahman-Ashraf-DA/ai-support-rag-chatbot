import os
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


SECTIONS = [
    ("ACME Inc. — Customer Support Knowledge Base (FAQ)", None),
    (
        "1. Shipping Policy",
        "ACME Inc. ships orders Monday through Friday excluding public holidays. Orders placed "
        "before 2:00 PM EST are processed the same business day; orders placed after 2:00 PM EST "
        "ship the next business day. We offer two delivery tiers across all regions we serve: "
        "Standard Shipping takes 4 to 6 business days and costs $6.99 flat rate, or is completely "
        "free on orders of $75.00 or more before tax. Express Shipping takes 1 to 2 business days "
        "and costs $18.99 regardless of order total. Heavy appliances over 15 kg may incur an "
        "additional $12.00 freight surcharge displayed clearly at checkout. Currently, ACME Inc. "
        "ships within the continental United States and Canada only; international shipping is not "
        "available.",
    ),
    (
        "2. Returns & Refunds",
        "Customer satisfaction is important to ACME Inc. Unused, unopened items in their original "
        "packaging with tags and accessories intact may be returned within 30 calendar days of the "
        "delivery date. To initiate a return, visit acme-example.com/returns with your order number "
        "and email address to generate a prepaid shipping label. Return shipping is free for "
        "defective, damaged-in-transit, or incorrect items. For standard change-of-mind returns, a "
        "$7.95 return label fee is deducted from your refund. Final-sale clearance items, opened "
        "personal audio earbuds, and digital gift cards are non-returnable. Once our warehouse "
        "receives and inspects the returned package (usually within 2 business days of arrival), "
        "refunds are issued to the original payment method within 5 to 7 business days.",
    ),
    (
        "3. Payment Methods",
        "ACME Inc. accepts major credit and debit cards including Visa, Mastercard, and American "
        "Express, as well as PayPal, Apple Pay, and official ACME Gift Cards. All card transactions "
        "are processed over encrypted TLS connections and charged in USD at the time the order is "
        "confirmed. Split payments between one ACME Gift Card and one credit card are supported at "
        "checkout. Please note that we do not accept cash on delivery (COD), personal checks, wire "
        "transfers, or cryptocurrency. If a payment fails due to billing mismatch or insufficient "
        "funds, please verify your card details or contact your issuing bank before retrying.",
    ),
    (
        "4. Order Tracking",
        "As soon as your order leaves our fulfillment center, you will receive a shipping "
        "confirmation email containing a carrier tracking number and direct link within 24 hours. "
        "You can also check real-time order status anytime at acme-example.com/track by entering "
        "your order number (for example, ACME-10421) and the email address used at checkout. "
        "Please allow up to 12 hours after receiving your tracking number for the carrier website "
        "to display the first scan update. If a package shows delivered but cannot be located after "
        "checking with neighbors or building reception, contact Support within 48 hours so we can "
        "open a carrier investigation.",
    ),
    (
        "5. Product Warranty",
        "All ACME-branded electronics and smart home accessories come with a 12-month limited "
        "manufacturer warranty starting from the original delivery date. This warranty covers "
        "defects in materials, internal circuitry, and workmanship under normal household use. If "
        "a covered defect occurs within the 12-month period, ACME Inc. will repair or replace the "
        "unit free of charge, or provide store credit if the model is discontinued. The warranty "
        "does not cover accidental drops, liquid or water damage, unauthorized third-party "
        "repairs, cosmetic scratches, or normal battery wear over time. Proof of purchase (order "
        "number or email receipt) is required for all warranty claims.",
    ),
    (
        "6. Contact Hours & Human Support",
        "Our Customer Support team is available Monday through Friday from 9:00 AM to 6:00 PM EST, "
        "and Saturday from 10:00 AM to 4:00 PM EST. We are closed on Sundays and major holidays. "
        "For account-specific actions such as manual order cancellation, address changes after "
        "dispatch, billing disputes, or warranty replacements, please ask to speak with a human "
        "agent. You can also reach our support desk by email at support@acme-example.com (typical "
        "response within 1 business day) or by phone at +1-800-555-0199 during business hours.",
    ),
]


def main():
    out_path = os.path.join("knowledge_base", "acme_faq.pdf")
    doc = SimpleDocTemplate(out_path, pagesize=LETTER)
    styles = getSampleStyleSheet()
    story = []
    for title, body in SECTIONS:
        if body is None:
            story.append(Paragraph(title, styles["Title"]))
            story.append(Spacer(1, 12))
        else:
            story.append(Paragraph(title, styles["Heading2"]))
            story.append(Paragraph(body, styles["Normal"]))
            story.append(Spacer(1, 10))
    doc.build(story)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
