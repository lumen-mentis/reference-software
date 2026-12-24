"""Anthropic adapter: request shape and error mapping, without network calls."""

from __future__ import annotations

import os
from types import SimpleNamespace

import anthropic
import httpx2
import pytest

from chatbot_core import AIProviderError, AIRateLimitError, AITimeoutError
from chatbot_core.providers.anthropic_provider import (
    REFUSAL_FALLBACK_BETA,
    AnthropicProvider,
    AnthropicSettings,
)

REQUEST = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
SYNTHETIC_KEY = "sk-ant-test-SYNTHETIC-NOT-A-KEY"


def settings(**kw) -> AnthropicSettings:
    base = dict(api_key=SYNTHETIC_KEY, model="claude-opus-5-5", timeout_seconds=30.0,
                max_output_tokens=1000, effort="medium")
    base.update(kw)
    return AnthropicSettings(**base)


class StubMessages:
    def __init__(self, outcome):
        self.outcome = outcome
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


def stub_client(outcome, *, beta: bool = True):
    standard, beta_messages = StubMessages(outcome), StubMessages(outcome)
    client = SimpleNamespace(messages=standard, beta=SimpleNamespace(messages=beta_messages))
    return client, (beta_messages if beta else standard)


def response(text="answer", stop_reason="end_turn"):
    return SimpleNamespace(
        stop_reason=stop_reason,
        content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)],
    )


MESSAGES = [{"role": "user", "content": "q"}]


def test_request_uses_separate_system_and_contract_messages():
    client, messages = stub_client(response("hello"))
    provider = AnthropicProvider(settings(), client=client)
    assert provider.complete("SYSTEM", MESSAGES) == "hello"
    kw = messages.kwargs
    assert client.messages.kwargs is None  # beta endpoint used for server-side fallback
    assert kw["system"] == "SYSTEM"
    assert kw["messages"] == MESSAGES
    assert kw["model"] == "claude-opus-5-5"
    assert kw["max_tokens"] == 1000
    assert kw["output_config"] == {"effort": "medium"}
    assert kw["betas"] == [REFUSAL_FALLBACK_BETA]
    assert kw["fallbacks"] == "default"
    assert "temperature" not in kw


def test_fallback_can_be_disabled():
    client, messages = stub_client(response(), beta=False)
    AnthropicProvider(settings(refusal_fallback=False, effort=None), client=client).complete("S", MESSAGES)
    assert client.beta.messages.kwargs is None  # standard endpoint used
    assert "betas" not in messages.kwargs and "fallbacks" not in messages.kwargs
    assert "output_config" not in messages.kwargs


def status_error(cls, status):
    return cls("upstream detail SHOULD-NOT-LEAK", response=httpx2.Response(status, request=REQUEST), body=None)


@pytest.mark.parametrize(
    "exc, expected",
    [
        (anthropic.APITimeoutError(request=REQUEST), AITimeoutError),
        (status_error(anthropic.GatewayTimeoutError, 504), AITimeoutError),
        (status_error(anthropic.RateLimitError, 429), AIRateLimitError),
        (status_error(anthropic.AuthenticationError, 401), AIProviderError),
        (status_error(anthropic.BadRequestError, 400), AIProviderError),
        (status_error(anthropic.InternalServerError, 500), AIProviderError),
        (anthropic.APIConnectionError(request=REQUEST), AIProviderError),
    ],
)
def test_sdk_errors_map_to_neutral_errors(exc, expected):
    client, _ = stub_client(exc)
    with pytest.raises(expected) as info:
        AnthropicProvider(settings(), client=client).complete("S", MESSAGES)
    assert "SHOULD-NOT-LEAK" not in str(info.value)


@pytest.mark.parametrize("resp", [response(stop_reason="refusal"), response(text="   ")])
def test_refusal_or_blank_is_provider_error(resp):
    client, _ = stub_client(resp)
    with pytest.raises(AIProviderError):
        AnthropicProvider(settings(), client=client).complete("S", MESSAGES)


def test_settings_repr_hides_key():
    assert SYNTHETIC_KEY not in repr(settings())


def test_missing_key_rejected():
    with pytest.raises(ValueError):
        AnthropicProvider(settings(api_key=""), client=object())


@pytest.mark.live_ai
@pytest.mark.skipif(os.environ.get("RUN_LIVE_AI") != "1", reason="live, billed AI call requires RUN_LIVE_AI=1 and authorization")
def test_live_anthropic_call():  # pragma: no cover - opt-in only
    provider = AnthropicProvider(settings(api_key=os.environ["AI_API_KEY"], model=os.environ.get("AI_MODEL", "claude-opus-5-5"), effort="low"))
    assert provider.complete("Answer in one short sentence.", [{"role": "user", "content": "Say hello."}]).strip()
