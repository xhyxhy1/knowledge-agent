"""Plain text / Markdown parser."""
from __future__ import annotations


def parse_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()
