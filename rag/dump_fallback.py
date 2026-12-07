"""Export ingested chunks to knowledge_base/fallback_chunks.json.

Use this after ingestion succeeds, so the demo can fall back to local chunks
if the DB is unavailable.
"""

from __future__ import annotations

import json
from pathlib import Path

from .db import get_conn


def main() -> None:
    out = Path("knowledge_base/fallback_chunks.json")
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT d.filename, c.chunk_index, c.content
                FROM document_chunks c
                JOIN documents d ON d.id = c.document_id
                ORDER BY d.filename, c.chunk_index
                """
            )
            rows = cur.fetchall()

    payload = [
        {"document": filename, "chunk_index": int(chunk_index), "content": content, "score": 0.9}
        for filename, chunk_index, content in rows
    ]
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(payload)} chunks to {out}")


if __name__ == "__main__":
    main()
