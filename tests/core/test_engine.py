"""Engine: static system instruction separated from AIContext (PF03)."""

import pytest

from chatbot_core import AIProviderError, ChatEngine, ContextError, ProfilePolicy
from chatbot_core.providers.fake import FakeProvider


def policy(roles=()) -> ProfilePolicy:
    return ProfilePolicy(
        profile_id="sample",
        version="1",
        name="Sample",
        description="Sample profile",
        roles=tuple(r for r, _ in roles),
        system_prompt="SYSTEM-RULES",
        role_prompts=tuple(roles),
        default_window=5,
    )


def test_system_instruction_passed_separately_and_once():
    fake = FakeProvider()
    engine = ChatEngine(policy(), fake)
    messages = [{"role": "user", "content": "hello"}]
    assert engine.generate(messages).startswith("[fake answer] hello")
    assert len(fake.calls) == 1
    assert fake.calls[0].system == "SYSTEM-RULES"
    assert fake.calls[0].messages == messages
    assert all("SYSTEM-RULES" not in m["content"] for m in fake.calls[0].messages)


def test_role_prompts_are_combined_in_declared_order():
    fake = FakeProvider()
    ChatEngine(policy((("alpha", "ALPHA"), ("beta", "BETA"))), fake).generate(
        [{"role": "user", "content": "q"}]
    )
    assert fake.calls[0].system == "SYSTEM-RULES\n\nALPHA\n\nBETA"


def test_invalid_context_is_rejected_before_provider_call():
    fake = FakeProvider()
    with pytest.raises(ContextError):
        ChatEngine(policy(), fake).generate([{"role": "assistant", "content": "x"}])
    assert fake.calls == []


@pytest.mark.parametrize("answer", ["", "   \n"])
def test_blank_answer_is_provider_error(answer):
    fake = FakeProvider(script=[answer])
    with pytest.raises(AIProviderError):
        ChatEngine(policy(), fake).generate([{"role": "user", "content": "q"}])


def test_policy_repr_hides_prompt_text():
    assert "SYSTEM-RULES" not in repr(policy())

