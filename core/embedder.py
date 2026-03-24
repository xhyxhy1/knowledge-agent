"""Embedding module – supports local sentence-transformers or OpenAI API."""
from __future__ import annotations

import os
from typing import List

import config


class Embedder:
    def __init__(self):
        self.provider = config.EMBEDDING_PROVIDER
        self._model = None

    # ── lazy init ──────────────────────────────────────────────────────────
    def _load_local(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(
                config.LOCAL_EMBEDDING_MODEL,
                cache_folder=str(config.DATA_DIR / "models" / "hf"),
            )

    def _openai_client(self):
        import openai
        return openai.OpenAI(api_key=config.OPENAI_API_KEY)

    # ── public API ─────────────────────────────────────────────────────────
    def encode(self, texts: List[str]) -> List[List[float]]:
        """Return list of embedding vectors for a list of strings."""
        if not texts:
            return []
        if self.provider == "local":
            self._load_local()
            vectors = self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return [v.tolist() for v in vectors]
        else:  # openai
            client = self._openai_client()
            resp = client.embeddings.create(
                model=config.OPENAI_EMBEDDING_MODEL,
                input=texts,
            )
            return [item.embedding for item in resp.data]

    def encode_one(self, text: str) -> List[float]:
        return self.encode([text])[0]


# module-level singleton
_embedder: Embedder | None = None


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder
