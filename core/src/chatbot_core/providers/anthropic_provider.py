"""Anthropic Claude Messages API adapter.

Translates the neutral (system instruction + AIContext) input into a single
Messages API request and maps SDK failures to neutral core errors. Upstream
error bodies are never propagated: only the error category leaves this module.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import anthropic

from chatbot_core.errors import AIProviderError, AIRateLimitError, AITimeoutError

REFUSAL_FALLBACK_BETA = "server-side-fallback-2026-07-01"


@dataclass(frozen=True)
class AnthropicSettings:
    api_key: str
    model: str
    timeout_seconds: float
    max_output_tokens: int
    effort: str | None = None
    max_retries: int = 0
    refusal_fallback: bool = True

    def __repr__(self) -> str:  # never print the key
        return (
            f"AnthropicSettings(model={self.model!r}, timeout_seconds={self.timeout_seconds!r}, "
            f"max_output_tokens={self.max_output_tokens!r}, effort={self.effort!r})"
        )


class AnthropicProvider:
    """Synchronous single-call adapter around ``anthropic.Anthropic``."""

    def __init__(self, settings: AnthropicSettings, client: Any | None = None) -> None:
        if not settings.api_key:
            raise ValueError("an Anthropic API key is required")
        self._settings = settings
        # max_retries defaults to 0 so the configured timeout bounds the whole
        # call (SDK retries would multiply wall-clock time).
        self._client = client or anthropic.Anthropic(
            api_key=settings.api_key,
            timeout=settings.timeout_seconds,
            max_retries=settings.max_retries,
        )

    def _request(self, system: str, messages: Sequence[dict[str, str]]) -> Any:
        params: dict[str, Any] = {
            "model": self._settings.model,
            "max_tokens": self._settings.max_output_tokens,
            "system": system,
            "messages": [dict(m) for m in messages],
        }
        if self._settings.effort:
            params["output_config"] = {"effort": self._settings.effort}
        if self._settings.refusal_fallback:
            return self._client.beta.messages.create(
                betas=[REFUSAL_FALLBACK_BETA], fallbacks="default", **params
            )
        return self._client.messages.create(**params)

    def complete(self, system: str, messages: Sequence[dict[str, str]]) -> str:
        try:
            response = self._request(system, messages)
        except anthropic.APITimeoutError as exc:
            raise AITimeoutError("AI provider timed out") from exc
        except anthropic.GatewayTimeoutError as exc:
            raise AITimeoutError("AI provider timed out") from exc
        except anthropic.RateLimitError as exc:
            raise AIRateLimitError("AI provider rate limit") from exc
        except anthropic.APIStatusError as exc:
            raise AIProviderError(f"AI provider error status {exc.status_code}") from exc
        except anthropic.APIConnectionError as exc:
            raise AIProviderError("AI provider connection failed") from exc
        except anthropic.AnthropicError as exc:
            raise AIProviderError("AI provider client error") from exc

        if getattr(response, "stop_reason", None) == "refusal":
            raise AIProviderError("AI provider declined the request")
        text = "".join(
            block.text
            for block in getattr(response, "content", []) or []
            if getattr(block, "type", None) == "text"
        )
        if not text.strip():
            raise AIProviderError("AI provider returned an empty answer")
        return text
