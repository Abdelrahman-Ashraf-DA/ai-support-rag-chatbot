from __future__ import annotations

import argparse
import json
from pathlib import Path

from pypdf import PdfReader

from .chunking import chunk_text
from .db import get_conn
from .embeddings import embed_texts


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n\n".join(pages)


def ingest_pdf(path: str, filename: str) -> dict:
    """Ingest a text PDF into PostgreSQL/pgvector.

    Returns: {"document_id": int, "filename": str, "chunks": int, "status": "ready"}
    """
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    text = extract_text_from_pdf(str(pdf_path))
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("No text chunks extracted from PDF. Make sure it is a text PDF, not a scan.")

    embeddings = embed_texts(chunks)
    if len(embeddings) != len(chunks):
        raise RuntimeError("Embedding count does not match chunk count.")

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO documents (filename, status) VALUES (%s, %s) RETURNING id",
                (filename, "ready"),
            )
            document_id = int(cur.fetchone()[0])

            rows = [
                (document_id, idx, content, embedding)
                for idx, (content, embedding) in enumerate(zip(chunks, embeddings))
            ]
            cur.executemany(
                """
                INSERT INTO document_chunks (document_id, chunk_index, content, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                rows,
            )

    return {"document_id": document_id, "filename": filename, "chunks": len(chunks), "status": "ready"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest a PDF into the RAG database.")
    parser.add_argument("path", help="Path to PDF file")
    parser.add_argument("--filename", help="Stored filename (defaults to the PDF file name)")
    args = parser.parse_args()

    path = Path(args.path)
    result = ingest_pdf(str(path), args.filename or path.name)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
