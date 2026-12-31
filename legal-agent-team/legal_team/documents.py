from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader


def extract_text(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = [(page.extract_text() or "").strip() for page in reader.pages]
        text = "\n\n".join(page for page in pages if page)
    else:
        text = data.decode("utf-8", errors="replace").strip()
    if not text:
        raise ValueError("No readable text found in the uploaded document.")
    return text


def excerpt(text: str, limit: int = 12000) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + "..."
