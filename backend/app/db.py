import os
import psycopg2
from psycopg2.extras import Json, RealDictCursor


def _db_enabled() -> bool:
    if os.getenv("LOG_TO_DB", "true").lower() == "false":
        return False
    url = os.getenv("DATABASE_URL", "")
    return bool(url) and "POSTGRES_USER:POSTGRES_PASSWORD" not in url


def get_conn():
    """Open a PostgreSQL connection using DATABASE_URL."""
    return psycopg2.connect(os.environ["DATABASE_URL"])


def log_message(session_id: str, role: str, content: str, sources=None) -> None:
    """Persist a user or assistant message; never crash chat on logging failure."""
    if not _db_enabled():
        return
    conn = None
    try:
        conn = get_conn()
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (session_id, role, content, sources) VALUES (%s, %s, %s, %s)",
                (session_id, role, content, Json(sources) if sources is not None else None),
            )
    except Exception as exc:
        print("log_message failed:", exc)
    finally:
        if conn is not None:
            conn.close()


def log_handoff(session_id: str, question: str) -> None:
    """Persist a human-handoff event; never crash chat on logging failure."""
    if not _db_enabled():
        return
    conn = None
    try:
        conn = get_conn()
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO handoffs (session_id, question) VALUES (%s, %s)",
                (session_id, question),
            )
    except Exception as exc:
        print("log_handoff failed:", exc)
    finally:
        if conn is not None:
            conn.close()


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    """Run a SELECT query and return rows as dictionaries."""
    if not _db_enabled():
        return []
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()
