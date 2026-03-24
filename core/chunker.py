"""Text chunker – splits documents into overlapping token-aware chunks."""
from __future__ import annotations

import re
from typing import List, Dict


def _approx_tokens(text: str) -> int:
    """Rough token count: ~4 chars per token for English."""
    return len(text) // 4


def chunk_text(
    text: str,
    doc_id: str,
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> List[Dict]:
    """
    Split *text* into overlapping chunks and return list of dicts:
      {id, content, chunk_index, total_chunks (estimated)}
    Strategy: split on double-newlines (paragraphs) first; if a paragraph
    exceeds chunk_size tokens, split by sentences.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]

    # merge short paragraphs; split long ones by sentence
    segments: List[str] = []
    buf = ""
    for para in paragraphs:
        if _approx_tokens(para) > chunk_size:
            # flush buffer first
            if buf:
                segments.append(buf)
                buf = ""
            # split by sentence
            sentences = re.split(r"(?<=[.!?])\s+", para)
            sent_buf = ""
            for sent in sentences:
                if _approx_tokens(sent_buf + " " + sent) > chunk_size and sent_buf:
                    segments.append(sent_buf.strip())
                    sent_buf = sent
                else:
                    sent_buf = (sent_buf + " " + sent).strip()
            if sent_buf:
                segments.append(sent_buf)
        else:
            candidate = (buf + "\n\n" + para).strip()
            if _approx_tokens(candidate) > chunk_size and buf:
                segments.append(buf)
                buf = para
            else:
                buf = candidate
    if buf:
        segments.append(buf)

    # apply overlap: prepend tail of previous segment
    overlap_chars = chunk_overlap * 4
    chunks = []
    prev_tail = ""
    for i, seg in enumerate(segments):
        content = (prev_tail + " " + seg).strip() if prev_tail else seg
        chunks.append({
            "id": f"{doc_id}::chunk_{i}",
            "content": content,
            "chunk_index": i,
        })
        prev_tail = seg[-overlap_chars:] if len(seg) > overlap_chars else seg

    # patch total
    total = len(chunks)
    for c in chunks:
        c["total_chunks"] = total
    return chunks
