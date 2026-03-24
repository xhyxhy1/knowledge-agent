"""Hybrid search: vector (ChromaDB) + keyword (SQLite FTS5), fused with RRF."""
from __future__ import annotations

from typing import List, Dict, Optional

import config
from core.embedder import get_embedder
from core.vector_store import get_store
from core.metadata_store import get_meta


def _rrf(ranked_lists: List[List[str]], k: int = 60) -> List[str]:
    """Reciprocal Rank Fusion over multiple ranked ID lists."""
    scores: Dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, item_id in enumerate(ranked, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=lambda x: scores[x], reverse=True)


def hybrid_search(
    query: str,
    top_k: int = None,
    tag_filter: Optional[str] = None,
) -> List[Dict]:
    """
    Returns up to *top_k* chunks ranked by RRF of vector + keyword search.
    Each chunk dict: {id, content, metadata, score, rank_source}
    """
    final_k = top_k or config.FINAL_TOP_K
    embedder = get_embedder()
    store = get_store()
    meta = get_meta()

    # ── vector search ────────────────────────────────────────────────────
    where = None
    if tag_filter:
        where = {"$contains": {"tags": tag_filter}}  # stored as comma-string
    q_emb = embedder.encode_one(query)
    vec_results = store.query(q_emb, n_results=config.VECTOR_TOP_K, where=where)
    vec_ids = [c["id"] for c in vec_results]
    vec_by_id = {c["id"]: c for c in vec_results}

    # ── keyword search (FTS5) ────────────────────────────────────────────
    fts_results = meta.fts_search(query, limit=config.KEYWORD_TOP_K)
    kw_ids = [r["chunk_id"] for r in fts_results]
    kw_by_id: Dict[str, Dict] = {}
    for r in fts_results:
        kw_by_id[r["chunk_id"]] = {
            "id": r["chunk_id"],
            "content": r["content"],
            "metadata": {"document_id": r["document_id"]},
            "score": abs(r["score"]),
        }

    # ── RRF fusion ───────────────────────────────────────────────────────
    fused = _rrf([vec_ids, kw_ids])[:final_k]

    # Build result list (prefer richer vector metadata)
    results = []
    for chunk_id in fused:
        if chunk_id in vec_by_id:
            chunk = dict(vec_by_id[chunk_id])
        elif chunk_id in kw_by_id:
            chunk = dict(kw_by_id[chunk_id])
        else:
            continue
        results.append(chunk)
    return results
