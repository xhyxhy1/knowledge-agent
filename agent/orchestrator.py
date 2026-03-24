"""Agent orchestrator: multi-turn Tool Use loop with Claude."""
from __future__ import annotations

import json
import uuid
from typing import List, Dict, Optional, Iterator

from agent.claude_client import chat
from agent.tools import TOOLS
from agent.tool_executor import execute_tool
from core.metadata_store import get_meta

SYSTEM_PROMPT = """\
You are a personal knowledge assistant. The user has a private knowledge base of academic papers and notes.

When answering questions:
1. ALWAYS call `search_knowledge` first to retrieve relevant context from the knowledge base.
2. If the knowledge base lacks sufficient information AND the question requires current data, call `web_search`.
3. Base your answer on retrieved content. Cite sources by title when referencing stored documents.
4. If neither the knowledge base nor web search yields relevant info, say so clearly and answer from your training knowledge.

Be concise, accurate, and academically rigorous.\
"""


def run_agent(
    user_message: str,
    conversation_id: Optional[str] = None,
    history: Optional[List[Dict]] = None,
) -> Dict:
    """
    Run one user turn through the agent loop.
    Returns {answer, sources, conversation_id, tool_calls_made}
    """
    meta = get_meta()
    if not conversation_id:
        conversation_id = str(uuid.uuid4())
        meta.create_conversation(conversation_id)

    messages: List[Dict] = list(history or [])
    messages.append({"role": "user", "content": user_message})
    meta.insert_message(conversation_id, "user", user_message)

    tool_calls_made = []
    cited_doc_ids: List[str] = []

    # Agentic loop
    while True:
        response = chat(messages=messages, system=SYSTEM_PROMPT, tools=TOOLS)

        # Collect any text content
        answer_parts: List[str] = []
        tool_uses = []
        for block in response.content:
            if block.type == "text":
                answer_parts.append(block.text)
            elif block.type == "tool_use":
                tool_uses.append(block)

        if not tool_uses:
            # Final answer
            final_answer = "\n".join(answer_parts)
            meta.insert_message(conversation_id, "assistant", final_answer, cited_doc_ids)
            return {
                "answer": final_answer,
                "conversation_id": conversation_id,
                "tool_calls_made": tool_calls_made,
                "cited_doc_ids": cited_doc_ids,
            }

        # Append assistant message with tool use blocks
        messages.append({"role": "assistant", "content": response.content})

        # Execute tools and build tool_result messages
        tool_results = []
        for tu in tool_uses:
            tool_calls_made.append({"name": tu.name, "inputs": tu.input})
            result_text = execute_tool(tu.name, tu.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tu.id,
                "content": result_text,
            })

        messages.append({"role": "user", "content": tool_results})
        # loop continues → Claude processes tool results and either answers or calls more tools
