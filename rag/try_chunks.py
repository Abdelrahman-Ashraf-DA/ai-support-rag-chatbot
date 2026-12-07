from rag.ingest import extract_text_from_pdf
from rag.chunking import chunk_text

text = extract_text_from_pdf("knowledge_base/acme_faq.pdf")
chunks = chunk_text(text)
print("characters:", len(text))
print("chunks:", len(chunks))
if chunks:
    print("first chunk:", chunks[0][:200])
