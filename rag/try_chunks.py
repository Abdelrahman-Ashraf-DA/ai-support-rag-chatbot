from rag.pdf_text import extract_text
from rag.chunking import chunk_text

text = extract_text("knowledge_base/acme_faq.pdf")
chunks = chunk_text(text)
print("characters:", len(text))
print("chunks:", len(chunks))
if chunks:
    print("first chunk:", chunks[0][:200])
