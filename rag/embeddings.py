from __future__ import annotations

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")


def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Set it in .env (do not commit .env).")
    return OpenAI(api_key=api_key)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    client = get_openai_client()
    # OpenAI embeddings API accepts a list of inputs.
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    # Preserve input order.
    data = sorted(response.data, key=lambda item: item.index)
    return [item.embedding for item in data]


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
