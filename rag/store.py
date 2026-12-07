import os
import psycopg2
from . import config  # noqa: F401  (loads .env)


def get_conn():
    """Open a PostgreSQL connection using DATABASE_URL."""
    return psycopg2.connect(os.environ["DATABASE_URL"])


def to_vec(v: list[float]) -> str:
    """Format a float embedding vector as a pgvector literal."""
    return "[" + ",".join(str(x) for x in v) + "]"
