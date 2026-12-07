import os
import sys
from .pdf_text import extract_text
from .chunking import chunk_text
from .embeddings import embed
from .store import get_conn, to_vec


def ingest_pdf(path: str, filename: str) -> dict:
    """Extract, chunk, embed, and store a PDF document in PostgreSQL/pgvector."""
    text = extract_text(path)
    chunks = chunk_text(text)
    vectors = embed(chunks)
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM documents WHERE filename = %s", (filename,))
                cur.execute(
                    "INSERT INTO documents (filename, status) VALUES (%s, 'ready') RETURNING id",
                    (filename,),
                )
                doc_id = cur.fetchone()[0]
                for i, (content, vec) in enumerate(zip(chunks, vectors)):
                    cur.execute(
                        "INSERT INTO document_chunks (document_id, chunk_index, content, embedding) "
                        "VALUES (%s, %s, %s, %s::vector)",
                        (doc_id, i, content, to_vec(vec)),
                    )
    finally:
        conn.close()
    return {"document_id": doc_id, "filename": filename, "chunks": len(chunks), "status": "ready"}


if __name__ == "__main__":
    p = sys.argv[1]
    print(ingest_pdf(p, os.path.basename(p)))
