"""Keep the model's context short, however long the saved session is.

The agent's session is saved in AgentCore Memory and replayed when the agent starts. Every rehearsal adds to it, and
the model re-reads all of it each turn: a measured turn took 4 s with a clean history and about 20 s with 600 old
messages, and the live agent hit read timeouts. The ghosts only need the last few turns, so we keep those.
"""

from __future__ import annotations

KEEP_MESSAGES = 16


def _is_clean_start(message: dict) -> bool:
    """A user message that is not the answer to a tool call, so the kept history never starts mid tool call."""
    if message.get("role") != "user":
        return False
    return not any("toolResult" in block for block in message.get("content", []) if isinstance(block, dict))


def trim_history(messages: list[dict], keep: int = KEEP_MESSAGES) -> list[dict]:
    """The last `keep` messages or a little fewer, starting on a clean user message."""
    if len(messages) <= keep:
        return messages
    tail = list(messages[-keep:])
    while tail and not _is_clean_start(tail[0]):
        tail.pop(0)
    return tail
