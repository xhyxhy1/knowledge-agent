"""ChromaDB vector store wrapper."""
from __future__ import annotations

from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

import config


class VectorStore:
    COLLECTION = "knowledge_base"

    def __init__(self):
        self._client = chromadb.PersistentClient(
            path=str(config.CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        self._col = self._client.get_or_create_collection(
            name=self.COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )

    # ── write ──────────────────────────────────────────────────────────────
    def add(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]],
    ):
        self._col.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def delete_by_document(self, document_id: str):
        """Delete all chunks belonging to a document."""
        results = self._col.get(where={"document_id": document_id})
        if results["ids"]:
            self._col.delete(ids=results["ids"])

    # ── read ───────────────────────────────────────────────────────────────
    def query(
        self,
        query_embedding: List[float],
        n_results: int = 20,
        where: Optional[Dict] = None,
    ) -> List[Dict[str, Any]]:
        kwargs: Dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": min(n_results, max(self._col.count(), 1)),
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            kwargs["where"] = where
        res = self._col.query(**kwargs)
        chunks = []
        for i, chunk_id in enumerate(res["ids"][0]):
            chunks.append({
                "id": chunk_id,
                "content": res["documents"][0][i],
                "metadata": res["metadatas"][0][i],
                "score": 1 - res["distances"][0][i],  # cosine distance → similarity
            })
        return chunks

    def count(self) -> int:
        return self._col.count()


_store: VectorStore | None = None


def get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store
