"""CHAT02 / internal AIContext contract (unit)."""

from dataclasses import dataclass

import pytest

from chatbot_core import ContextError, build_context, validate_context


@dataclass
class Pair:
    question: str
    answer: str


def pairs(n: int) -> list[Pair]:
    return [Pair(f"q{i}", f"a{i}") for i in range(1, n + 1)]


@pytest.mark.parametrize("count, expected_pairs", [(0, 0), (1, 1), (5, 5), (6, 5), (20, 5)])
def test_build_context_uses_at_most_five_recent_pairs(count, expected_pairs):
    messages = build_context(pairs(count), "current")
    assert len(messages) == expected_pairs * 2 + 1
    assert messages[-1] == {"role": "user", "content": "current"}
    used = pairs(count)[count - expected_pairs:]
    for i, pair in enumerate(used):
        assert messages[2 * i] == {"role": "user", "content": pair.question}
        assert messages[2 * i + 1] == {"role": "assistant", "content": pair.answer}


def test_build_context_rejects_window_above_contract():
    with pytest.raises(ContextError):
        build_context(pairs(1), "q", max_pairs=6)


@pytest.mark.parametrize(
    "messages",
    [
        [],
        [{"role": "assistant", "content": "a"}],
        [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a"}],
        [{"role": "user", "content": "q"}, {"role": "user", "content": "q"}, {"role": "user", "content": "q"}],
        [{"role": "system", "content": "s"}],
        [{"role": "user", "content": "   "}],
        [{"role": "user", "content": 1}],
        [{"role": "user", "content": "q", "extra": 1}],
        [{"role": "user", "content": "q"}] + [{"role": r, "content": "x"} for r in ["assistant", "user"] * 6],
        "not a list",
    ],
)
def test_validate_context_rejects_invalid(messages):
    with pytest.raises(ContextError):
        validate_context(messages)


def test_validate_context_accepts_eleven_messages():
    validate_context(build_context(pairs(5), "q"))
