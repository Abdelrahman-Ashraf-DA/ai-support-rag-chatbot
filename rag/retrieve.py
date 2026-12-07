from __future__ import annotations

import argparse
import json

from .db import get_conn
from .embeddings import embed_query


def search(query: str, top_k: int = 4) -> list[dict]:
    """Return the most similar chunks for a query.

    Returns: [{"document": str, "chunk_index": int, "content": str, "score": float}], best first
    """
    query = (query or "").strip()
    if not query:
        return []
    top_k = max(1, min(int(top_k), 20))

    query_embedding = embed_query(query)

    # pgvector cosine distance: smaller is closer. Convert to a similarity-like score.
    sql = """
    SELECT
      d.filename AS document,
      c.chunk_index,
      c.content,
      1 - (c.embedding <=> %s::vector) AS score
    FROM document_chunks c
    JOIN documents d ON d.id = c.document_id
    ORDER BY c.embedding <=> %s::vector
    LIMIT %s
    """

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (query_embedding, query_embedding, top_k))
            rows = cur.fetchall()

    results = []
    for document, chunk_index, content, score in rows:
        results.append(
            {
                "document": document,
                "chunk_index": int(chunk_index),
                "content": content,
                "score": float(score),
            }
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Search ingested RAG chunks.")
    parser.add_argument("query", help="Question to search for")
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args()

    results = search(args.query, args.top_k)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
