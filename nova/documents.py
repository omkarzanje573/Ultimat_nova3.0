from pathlib import Path

import pymupdf

from nova.files import _safe_target


def summarize_text(text: str, limit: int = 12) -> str:
    paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(paragraphs[:limit])


def read_pdf(relative: str) -> dict:
    target = _safe_target(relative)
    if target.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported")
    with pymupdf.open(target) as document:
        text = "\n".join(page.get_text() for page in document)
    return {
        "path": str(target),
        "pages": document.page_count,
        "summary": summarize_text(text),
    }
