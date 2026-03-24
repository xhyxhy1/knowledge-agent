#!/usr/bin/env python
"""Quick smoke test – verifies core imports and DB init."""
import sys
sys.path.insert(0, "/home/hy/agent")

print("Testing config...")
import config
print(f"  DATA_DIR = {config.DATA_DIR}")
print(f"  CHROMA_DIR = {config.CHROMA_DIR}")
print(f"  SQLITE_PATH = {config.SQLITE_PATH}")

print("Testing metadata_store...")
from core.metadata_store import get_meta
meta = get_meta()
print(f"  Documents in DB: {meta.count_documents()}")

print("Testing vector_store...")
from core.vector_store import get_store
store = get_store()
print(f"  Vectors in DB: {store.count()}")

print("Testing chunker...")
from core.chunker import chunk_text
chunks = chunk_text("Hello world. This is a test document.\n\nSecond paragraph here.", "test-doc")
print(f"  Chunks: {len(chunks)}")

print("\nAll tests passed!")
