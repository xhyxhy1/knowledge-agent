"""Unified ingestion entry point."""
from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import List, Optional

import config
from core.chunker import chunk_text
from core.embedder import get_embedder
from core.vector_store import get_store
from core.metadata_store import get_meta, file_hash


def _detect_parser(path: str):
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        from ingest.pdf_parser import parse_pdf
        return parse_pdf
    elif ext in (".txt", ".md", ".markdown", ".rst", ".py", ".js", ".ts", ".json", ".yaml", ".yml"):
        from ingest.text_parser import parse_text
        return parse_text
    elif ext in (".docx",):
        from ingest.docx_parser import parse_docx
        return parse_docx
    else:
        from ingest.text_parser import parse_text  # best-effort
        return parse_text


def ingest_file(
    path: str,
    title: Optional[str] = None,
    tags: Optional[List[str]] = None,
    force: bool = False,
) -> str:
    """Ingest a local file into the knowledge base. Returns document_id."""
    path = os.path.abspath(path)
    tags = tags or []
    title = title or Path(path).name

    meta = get_meta()

    # Dedup by file hash
    fhash = file_hash(path)
    existing_id = meta.document_exists_by_hash(fhash)
    if existing_id and not force:
        return existing_id  # already ingested

    parser = _detect_parser(path)
    raw_text = parser(path)

    return _ingest_text(
        text=raw_text,
        title=title,
        tags=tags,
        source_type="file",
        source_path=path,
        file_hash_val=fhash,
    )


def ingest_url(
    url: str,
    title: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> str:
    from ingest.url_parser import parse_url
    raw_text = parse_url(url)
    return _ingest_text(
        text=raw_text,
        title=title or url,
        tags=tags or [],
        source_type="url",
        source_path=url,
    )


def ingest_text(
    text: str,
    title: str,
    tags: Optional[List[str]] = None,
) -> str:
    return _ingest_text(
        text=text,
        title=title,
        tags=tags or [],
        source_type="text",
    )


def _ingest_text(
    text: str,
    title: str,
    tags: List[str],
    source_type: str,
    source_path: Optional[str] = None,
    file_hash_val: Optional[str] = None,
) -> str:
    doc_id = str(uuid.uuid4())
    meta = get_meta()
    store = get_store()
    embedder = get_embedder()

    chunks = chunk_text(text, doc_id, config.CHUNK_SIZE, config.CHUNK_OVERLAP)

    # Encode in batches
    texts = [c["content"] for c in chunks]
    embeddings = embedder.encode(texts)

    # Build ChromaDB metadata
    chroma_metadatas = []
    for c in chunks:
        chroma_metadatas.append({
            "document_id": doc_id,
            "chunk_index": c["chunk_index"],
            "title": title,
            "source_type": source_type,
            "source_path": source_path or "",
            "tags": ",".join(tags),
        })

    store.add(
        ids=[c["id"] for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=chroma_metadatas,
    )

    # FTS index
    meta.insert_chunks_fts(doc_id, chunks)

    # Document record
    meta.insert_document(
        doc_id=doc_id,
        title=title,
        source_type=source_type,
        source_path=source_path,
        file_hash=file_hash_val,
        chunk_count=len(chunks),
        char_count=len(text),
        tags=tags,
    )

    return doc_id
