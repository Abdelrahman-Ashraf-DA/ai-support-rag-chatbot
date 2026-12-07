from openai import OpenAI
from .config import EMBED_MODEL

_client = None


def embed(texts: list[str]) -> list[list[float]]:
    """Generate OpenAI embeddings in batches of 50."""
    global _client
    if _client is None:
        _client = OpenAI()
    out = []
    for i in range(0, len(texts), 50):
        resp = _client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 50])
        out.extend(d.embedding for d in resp.data)
    return out
