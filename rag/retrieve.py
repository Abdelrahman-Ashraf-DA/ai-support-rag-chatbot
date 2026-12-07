from .embeddings import embed
from .store import get_conn, to_vec


def search(query: str, top_k: int = 4) -> list[dict]:
    """Return top_k most similar chunks from pgvector ordered by cosine similarity."""
    qv = to_vec(embed([query])[0])
    sql = """
        SELECT d.filename, c.chunk_index, c.content, 1 - (c.embedding <=> %s::vector) AS score
        FROM document_chunks c
        JOIN documents d ON d.id = c.document_id
        ORDER BY c.embedding <=> %s::vector
        LIMIT %s
    """
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (qv, qv, top_k))
            rows = cur.fetchall()
    finally:
        conn.close()
    return [
        {"document": r[0], "chunk_index": r[1], "content": r[2], "score": float(r[3])}
        for r in rows
    ]
