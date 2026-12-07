from __future__ import annotations

import json
import os
from contextlib import contextmanager
from typing import Any

from .config import DATABASE_URL

try:
    import psycopg
    from psycopg.rows import dict_row
except Exception:  # psycopg not installed; DB features will be unavailable
    psycopg = None  # type: ignore
    dict_row = None  # type: ignore


def db_available() -> bool:
    if os.getenv("LOG_TO_DB", "true").strip().lower() == "false":
        return False
    if psycopg is None:
        return False
    return bool(DATABASE_URL) and "POSTGRES_USER:POSTGRES_PASSWORD" not in DATABASE_URL


@contextmanager
def get_conn():
    if psycopg is None:
        raise RuntimeError("psycopg is not installed")
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing")
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return list(cur.fetchall())


def execute(query: str, params: tuple[Any, ...] = ()) -> None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)


def log_message(session_id: str, role: str, content: str, sources: list[dict] | None = None) -> None:
    execute(
        """
        INSERT INTO messages (session_id, role, content, sources)
        VALUES (%s, %s, %s, %s::jsonb)
        """,
        (session_id, role, content, json.dumps(sources or [])),
    )


def log_handoff(session_id: str, question: str) -> None:
    execute(
        "INSERT INTO handoffs (session_id, question, status) VALUES (%s, %s, 'open')",
        (session_id, question),
    )
