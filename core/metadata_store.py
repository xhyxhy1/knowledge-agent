"""SQLite metadata store + FTS5 full-text search."""
from __future__ import annotations

import json
import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

import config

DDL = """
CREATE TABLE IF NOT EXISTS documents (
    id          TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    source_type TEXT NOT NULL DEFAULT 'file',
    source_path TEXT,
    file_hash   TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    updated_at  TEXT DEFAULT (datetime('now')),
    chunk_count INTEGER DEFAULT 0,
    char_count  INTEGER DEFAULT 0,
    tags        TEXT DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS conversations (
    id         TEXT PRIMARY KEY,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS messages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT REFERENCES conversations(id),
    role            TEXT NOT NULL,
    content         TEXT NOT NULL,
    created_at      TEXT DEFAULT (datetime('now')),
    cited_doc_ids   TEXT DEFAULT '[]'
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_chunks USING fts5(
    document_id UNINDEXED,
    chunk_id    UNINDEXED,
    content,
    tokenize    = "unicode61"
);
"""


class MetadataStore:
    def __init__(self, path: Path = config.SQLITE_PATH):
        self._path = str(path)
        self._init_db()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _init_db(self):
        with self._conn() as conn:
            conn.executescript(DDL)

    # ── documents ──────────────────────────────────────────────────────────
    def insert_document(
        self,
        doc_id: str,
        title: str,
        source_type: str,
        source_path: Optional[str],
        file_hash: Optional[str],
        chunk_count: int,
        char_count: int,
        tags: List[str],
    ):
        with self._conn() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO documents
                   (id, title, source_type, source_path, file_hash,
                    chunk_count, char_count, tags)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (doc_id, title, source_type, source_path, file_hash,
                 chunk_count, char_count, json.dumps(tags)),
            )

    def delete_document(self, doc_id: str):
        with self._conn() as conn:
            conn.execute("DELETE FROM documents WHERE id=?", (doc_id,))
            conn.execute("DELETE FROM fts_chunks WHERE document_id=?", (doc_id,))

    def get_document(self, doc_id: str) -> Optional[Dict]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
        return dict(row) if row else None

    def list_documents(
        self,
        tag: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict]:
        with self._conn() as conn:
            if tag:
                rows = conn.execute(
                    "SELECT * FROM documents WHERE tags LIKE ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (f'%"{tag}"%', limit, offset),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM documents ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (limit, offset),
                ).fetchall()
        return [dict(r) for r in rows]

    def document_exists_by_hash(self, file_hash: str) -> Optional[str]:
        """Return doc_id if hash already exists, else None."""
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id FROM documents WHERE file_hash=?", (file_hash,)
            ).fetchone()
        return row["id"] if row else None

    def count_documents(self) -> int:
        with self._conn() as conn:
            return conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]

    # ── FTS chunks ─────────────────────────────────────────────────────────
    def insert_chunks_fts(self, document_id: str, chunks: List[Dict]):
        """chunks: list of {id, content}"""
        with self._conn() as conn:
            conn.executemany(
                "INSERT INTO fts_chunks (document_id, chunk_id, content) VALUES (?,?,?)",
                [(document_id, c["id"], c["content"]) for c in chunks],
            )

    def fts_search(self, query: str, limit: int = 20) -> List[Dict]:
        safe = query.replace('"', '""')
        with self._conn() as conn:
            rows = conn.execute(
                """SELECT document_id, chunk_id, content,
                          rank as score
                   FROM fts_chunks
                   WHERE fts_chunks MATCH ?
                   ORDER BY rank
                   LIMIT ?""",
                (f'"{safe}"', limit),
            ).fetchall()
        return [dict(r) for r in rows]

    # ── conversations ──────────────────────────────────────────────────────
    def create_conversation(self, conv_id: str):
        with self._conn() as conn:
            conn.execute("INSERT OR IGNORE INTO conversations (id) VALUES (?)", (conv_id,))

    def insert_message(
        self,
        conv_id: str,
        role: str,
        content: str,
        cited_doc_ids: Optional[List[str]] = None,
    ):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO messages (conversation_id, role, content, cited_doc_ids) VALUES (?,?,?,?)",
                (conv_id, role, content, json.dumps(cited_doc_ids or [])),
            )

    def get_messages(self, conv_id: str, limit: int = 20) -> List[Dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
                (conv_id, limit),
            ).fetchall()
        return list(reversed([dict(r) for r in rows]))


_meta: MetadataStore | None = None


def get_meta() -> MetadataStore:
    global _meta
    if _meta is None:
        _meta = MetadataStore()
    return _meta


def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
