import json
import os
from rag.pdf_text import extract_text
from rag.chunking import chunk_text


def main():
    pdf_path = os.path.join("knowledge_base", "acme_faq.pdf")
    out_path = os.path.join("knowledge_base", "fallback_chunks.json")
    text = extract_text(pdf_path)
    chunks = chunk_text(text)
    payload = [
        {
            "document": "acme_faq.pdf",
            "chunk_index": i,
            "content": chunk,
            "score": 0.9,
        }
        for i, chunk in enumerate(chunks)
    ]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(payload)} fallback chunks to {out_path}")


if __name__ == "__main__":
    main()
