"""Chat engine: profile policy + provider + contract context validation."""

from __future__ import annotations

from collections.abc import Sequence

from chatbot_core.context import validate_context
from chatbot_core.errors import AIProviderError
from chatbot_core.profile import ProfilePolicy
from chatbot_core.providers.base import AIProvider


class ChatEngine:
    """Generates one answer per call using an injected, immutable policy.

    The static system instruction is assembled from the policy and passed to
    the provider separately; it never becomes part of the AIContext.
    """

    def __init__(self, policy: ProfilePolicy, provider: AIProvider) -> None:
        self._policy = policy
        self._provider = provider
        self._system = policy.system_instruction()

    @property
    def policy(self) -> ProfilePolicy:
        return self._policy

    def generate(self, messages: Sequence[dict[str, str]]) -> str:
        validate_context(messages)
        answer = self._provider.complete(self._system, list(messages))
        if not isinstance(answer, str) or not answer.strip():
            raise AIProviderError("AI provider returned an empty answer")
        if "\x00" in answer:
            raise AIProviderError("AI provider returned an invalid answer")
        try:
            answer.encode("utf-8")
        except UnicodeEncodeError:
            raise AIProviderError("AI provider returned an invalid answer") from None
        return answer
