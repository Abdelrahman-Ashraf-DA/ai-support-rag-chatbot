from .config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split normalized text into overlapping character chunks."""
    if size <= overlap:
        raise ValueError("CHUNK_SIZE must be greater than CHUNK_OVERLAP")
    normalized = " ".join(text.split())
    chunks, start = [], 0
    step = size - overlap
    while start < len(normalized):
        piece = normalized[start:start + size].strip()
        if piece:
            chunks.append(piece)
        start += step
    return chunks
