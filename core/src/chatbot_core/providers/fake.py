"""Deterministic fake provider for automated tests and offline demos.

It never performs network calls. It records every call (system instruction and
messages) so tests can assert context contents, isolation and call counts.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from chatbot_core.errors import AIError

Responder = Callable[[str, Sequence[dict[str, str]]], str]


def echo_responder(system: str, messages: Sequence[dict[str, str]]) -> str:
    """Default deterministic answer derived only from the current question."""
    question = messages[-1]["content"]
    prior_pairs = (len(messages) - 1) // 2
    return f"[fake answer] {question} (context pairs: {prior_pairs})"


@dataclass
class FakeCall:
    system: str
    messages: list[dict[str, str]]


@dataclass
class FakeProvider:
    """Scriptable deterministic provider.

    ``script`` items are consumed first (a string answer or an ``AIError``
    instance to raise); afterwards ``responder`` is used.
    """

    responder: Responder = echo_responder
    script: list[str | AIError] = field(default_factory=list)
    calls: list[FakeCall] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def complete(self, system: str, messages: Sequence[dict[str, str]]) -> str:
        with self._lock:
            self.calls.append(FakeCall(system, [dict(m) for m in messages]))
            item = self.script.pop(0) if self.script else None
        if isinstance(item, AIError):
            raise item
        if isinstance(item, str):
            return item
        return self.responder(system, messages)
