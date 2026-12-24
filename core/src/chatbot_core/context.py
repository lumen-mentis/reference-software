"""AIContext construction and validation (internal contract v0.1.1).

``AIContext`` is a list of ``{"role": "user" | "assistant", "content": str}``
messages: up to the most recent five successful Q/A pairs in chronological
order (user then assistant), followed by the current user question. Total
length is therefore 1..11 messages.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from chatbot_core.errors import ContextError

MAX_CONTEXT_PAIRS = 5
MAX_CONTEXT_MESSAGES = MAX_CONTEXT_PAIRS * 2 + 1
_ROLES = ("user", "assistant")


class QAPair(Protocol):
    """Anything exposing a stored question and answer (e.g. a chat record)."""

    @property
    def question(self) -> str: ...

    @property
    def answer(self) -> str: ...


def build_context(
    history: Sequence[QAPair], question: str, *, max_pairs: int = MAX_CONTEXT_PAIRS
) -> list[dict[str, str]]:
    """Build the AIContext from chronological history and the current question.

    ``history`` must be ordered oldest first. Only the last ``max_pairs`` pairs
    are used, so passing a longer history can never exceed the contract.
    """
    if not 0 <= max_pairs <= MAX_CONTEXT_PAIRS:
        raise ContextError("context window exceeds the contract maximum")
    recent = list(history)[-max_pairs:] if max_pairs else []
    messages: list[dict[str, str]] = []
    for pair in recent:
        messages.append({"role": "user", "content": pair.question})
        messages.append({"role": "assistant", "content": pair.answer})
    messages.append({"role": "user", "content": question})
    validate_context(messages)
    return messages


def validate_context(messages: Sequence[object]) -> None:
    """Validate shape, size, alternation and final role of an AIContext."""
    if not isinstance(messages, Sequence) or isinstance(messages, (str, bytes)):
        raise ContextError("context must be a list of messages")
    if not 1 <= len(messages) <= MAX_CONTEXT_MESSAGES:
        raise ContextError("context must contain 1 to 11 messages")
    if len(messages) % 2 != 1:
        raise ContextError("context must be Q/A pairs followed by one question")
    for index, message in enumerate(messages):
        if not isinstance(message, dict) or set(message) != {"role", "content"}:
            raise ContextError("each message must have exactly role and content")
        role, content = message["role"], message["content"]
        if role not in _ROLES:
            raise ContextError("message role must be user or assistant")
        expected = "user" if index % 2 == 0 else "assistant"
        if role != expected:
            raise ContextError("messages must alternate user and assistant")
        if not isinstance(content, str) or not content.strip():
            raise ContextError("message content must be a non-empty string")
