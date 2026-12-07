import sys
from rag.retrieve import search

query = " ".join(sys.argv[1:]) or "What is the return policy?"
for r in search(query, top_k=3):
    print(round(r["score"], 3), r["document"], r["chunk_index"], "|", r["content"][:100])
