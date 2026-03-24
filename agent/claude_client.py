"""Thin wrapper around the Anthropic SDK."""
from __future__ import annotations

from typing import List, Dict, Optional
import anthropic
import config


def create_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def chat(
    messages: List[Dict],
    system: str = "",
    tools: Optional[List[Dict]] = None,
    model: Optional[str] = None,
) -> anthropic.types.Message:
    client = create_client()
    kwargs: Dict = {
        "model": model or config.CLAUDE_MODEL,
        "max_tokens": config.CLAUDE_MAX_TOKENS,
        "temperature": config.CLAUDE_TEMPERATURE,
        "messages": messages,
    }
    if system:
        kwargs["system"] = system
    if tools:
        kwargs["tools"] = tools
    return client.messages.create(**kwargs)
