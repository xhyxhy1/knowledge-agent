"""PDF parser using PyMuPDF."""
from __future__ import annotations


def parse_pdf(path: str) -> str:
    import fitz  # PyMuPDF
    doc = fitz.open(path)
    pages = []
    for page in doc:
        pages.append(page.get_text())
    return "\n\n".join(pages)
