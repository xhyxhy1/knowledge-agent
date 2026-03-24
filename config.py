import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Data directory ──────────────────────────────────────────────────────────
# Prefer /data/knowledge-agent (430 GB free on /data partition).
# Falls back to / partition (/opt) then home as last resort.
def _find_data_dir() -> Path:
    for candidate in [Path("/data/knowledge-agent"), Path("/opt/knowledge-agent")]:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            if os.access(candidate, os.W_OK):
                return candidate
        except PermissionError:
            continue
    return Path.home() / "knowledge-agent-data"

DATA_DIR = _find_data_dir()

# Force HuggingFace / torch caches to DATA_DIR to keep /home free
os.environ.setdefault("HF_HOME",            str(DATA_DIR / "models" / "hf"))
os.environ.setdefault("TRANSFORMERS_CACHE",  str(DATA_DIR / "models" / "transformers"))
os.environ.setdefault("TORCH_HOME",          str(DATA_DIR / "models" / "torch"))

CHROMA_DIR   = DATA_DIR / "db" / "chroma"
SQLITE_PATH  = DATA_DIR / "db" / "knowledge.db"
UPLOADS_DIR  = DATA_DIR / "uploads"

# Create all required dirs at import time
for _d in (CHROMA_DIR, SQLITE_PATH.parent, UPLOADS_DIR, DATA_DIR / "models" / "hf"):
    _d.mkdir(parents=True, exist_ok=True)

# ── Embedding ────────────────────────────────────────────────────────────────
EMBEDDING_PROVIDER    = os.getenv("EMBEDDING_PROVIDER", "local")   # "local" | "openai"
LOCAL_EMBEDDING_MODEL = "BAAI/bge-large-en-v1.5"   # 768-dim, English-optimised
EMBEDDING_DIMENSION   = 768
OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"

# ── Claude ──────────────────────────────────────────────────────────────────
CLAUDE_MODEL      = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
CLAUDE_MAX_TOKENS = 4096
CLAUDE_TEMPERATURE = 0.3

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")
TAVILY_API_KEY    = os.getenv("TAVILY_API_KEY", "")

# ── Chunking ─────────────────────────────────────────────────────────────────
CHUNK_SIZE    = 800   # approximate tokens per chunk
CHUNK_OVERLAP = 100

# ── Retrieval ────────────────────────────────────────────────────────────────
VECTOR_TOP_K  = 20
KEYWORD_TOP_K = 20
FINAL_TOP_K   = 5     # chunks fed into Claude context
