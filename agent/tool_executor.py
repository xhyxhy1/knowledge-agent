"""Tool execution handlers."""
from __future__ import annotations

import json
from typing import Dict, Any

import config


def execute_tool(name: str, inputs: Dict[str, Any]) -> str:
    if name == "search_knowledge":
        return _search_knowledge(**inputs)
    elif name == "web_search":
        return _web_search(**inputs)
    elif name == "list_documents":
        return _list_documents(**inputs)
    elif name == "add_knowledge":
        return _add_knowledge(**inputs)
    else:
        return f"Unknown tool: {name}"


def _search_knowledge(query: str, tag_filter: str = None, top_k: int = 5) -> str:
    from core.hybrid_search import hybrid_search
    chunks = hybrid_search(query, top_k=top_k, tag_filter=tag_filter)
    if not chunks:
        return "No relevant documents found in the knowledge base."
    results = []
    for i, c in enumerate(chunks, 1):
        title = c.get("metadata", {}).get("title", "Unknown")
        results.append(f"[{i}] **{title}**\n{c['content'][:600]}")
    return "\n\n---\n\n".join(results)


def _web_search(query: str) -> str:
    if not config.TAVILY_API_KEY:
        return "Web search not configured (TAVILY_API_KEY missing)."
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=config.TAVILY_API_KEY)
        results = client.search(query, max_results=5)
        parts = []
        for r in results.get("results", []):
            parts.append(f"**{r.get('title', '')}** ({r.get('url', '')})\n{r.get('content', '')[:400]}")
        return "\n\n---\n\n".join(parts) if parts else "No results found."
    except Exception as e:
        return f"Web search error: {e}"


def _list_documents(tag: str = None, limit: int = 20) -> str:
    import json
    from core.metadata_store import get_meta
    meta = get_meta()
    docs = meta.list_documents(tag=tag, limit=limit)
    if not docs:
        return "No documents in knowledge base."
    lines = []
    for d in docs:
        tags = json.loads(d.get("tags", "[]"))
        lines.append(f"- **{d['title']}** (id: {d['id'][:8]}…, chunks: {d['chunk_count']}, tags: {tags})")
    return "\n".join(lines)


def _add_knowledge(content: str, title: str, tags=None) -> str:
    from ingest.ingester import ingest_text
    doc_id = ingest_text(content, title, tags=tags or [])
    return f"Stored as document {doc_id[:8]}… with {len(content)} characters."
