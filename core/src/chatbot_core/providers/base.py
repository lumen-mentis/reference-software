"""Provider port: the only boundary between the core and an AI service."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


class AIProvider(Protocol):
    """Single-call text generation.

    Implementations receive the server-only system instruction separately from
    the contract ``AIContext`` messages and must raise only
    :class:`chatbot_core.errors.AIError` subclasses for provider failures.
    """

    def complete(self, system: str, messages: Sequence[dict[str, str]]) -> str: ...
