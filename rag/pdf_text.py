from pypdf import PdfReader


def extract_text(path: str) -> str:
    """Extract selectable text from a PDF file."""
    reader = PdfReader(path)
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    if not text.strip():
        raise ValueError("No text found in PDF (maybe a scanned image)")
    return text
