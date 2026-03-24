"""Tool definitions for Claude Tool Use."""
from __future__ import annotations

TOOLS = [
    {
        "name": "search_knowledge",
        "description": (
            "Search the personal knowledge base for chunks relevant to the query. "
            "Use this before answering any question about stored documents."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query text"},
                "tag_filter": {"type": "string", "description": "Optional tag to restrict search"},
                "top_k": {"type": "integer", "default": 5, "description": "Number of results"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "web_search",
        "description": (
            "Search the web for up-to-date information not found in the knowledge base. "
            "Use sparingly, only when knowledge base results are insufficient."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Web search query"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "list_documents",
        "description": "List documents stored in the knowledge base.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tag": {"type": "string", "description": "Filter by tag (optional)"},
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "add_knowledge",
        "description": "Add a short text snippet to the knowledge base.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Text content to store"},
                "title": {"type": "string", "description": "Document title"},
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of tags",
                },
            },
            "required": ["content", "title"],
        },
    },
]
