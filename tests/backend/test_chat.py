"""CHAT01–CHAT04, DB03/DB04, ERR01–ERR04 (integration with deterministic fake AI)."""

from __future__ import annotations

import sqlite3

import pytest

from app.domain.errors import DatabaseError
from chatbot_core import AIProviderError, AIRateLimitError, AITimeoutError
from tests.conftest import ask, is_uuid, signup_and_login


def chat_count(tmp_path) -> int:
    return sqlite3.connect(tmp_path / "test.db").execute("SELECT count(*) FROM chats").fetchone()[0]


def test_chat_success_trims_and_commits(client, fake, tmp_path):
    signup_and_login(client, "hong")
    r = ask(client, "   FastAPI가 무엇인가요?\n ")
    assert r.status_code == 200
    data = r.json()["data"]
    assert set(data) == {"chat_id", "question", "answer", "created_at"}
    assert data["chat_id"] >= 1 and data["question"] == "FastAPI가 무엇인가요?"
    assert data["created_at"].endswith("Z") and data["answer"].strip()
    request_id = r.headers["x-request-id"]
    assert is_uuid(request_id)
    row = sqlite3.connect(tmp_path / "test.db").execute(
        "SELECT question, answer, request_id, user_id FROM chats WHERE id = ?", (data["chat_id"],)
    ).fetchone()
    assert row == (data["question"], data["answer"], request_id, 1)
    assert fake.calls[0].messages == [{"role": "user", "content": "FastAPI가 무엇인가요?"}]


def test_context_uses_last_five_successful_pairs_chronologically(client, fake):
    signup_and_login(client, "hong")
    for i in range(1, 7):
        fake.script.append(f"answer-{i}")
        assert ask(client, f"question-{i}").status_code == 200
    ask(client, "current")
    messages = fake.calls[-1].messages
    assert len(messages) == 11
    expected = []
    for i in range(2, 7):
        expected += [{"role": "user", "content": f"question-{i}"}, {"role": "assistant", "content": f"answer-{i}"}]
    assert messages == expected + [{"role": "user", "content": "current"}]


def test_system_prompt_not_in_context_or_response(client, fake, app):
    signup_and_login(client, "hong")
    r = ask(client, "hello")
    system_prompt = app.state.services.policy.system_prompt
    assert fake.calls[0].system.strip() == system_prompt.strip()
    assert all(system_prompt.strip() not in m["content"] for m in fake.calls[0].messages)
    assert system_prompt.strip()[:40] not in r.text


def test_context_isolated_between_users_and_kept_across_sessions(client_factory, fake):
    a, b = client_factory(), client_factory()
    signup_and_login(a, "alice")
    signup_and_login(b, "bobby")
    ask(a, "alice-secret-question")
    ask(b, "bob-question")
    assert all("alice" not in m["content"] for m in fake.calls[-1].messages)
    a2 = client_factory()
    assert a2.post("/api/auth/login", json={"username": "alice", "password": "Synthetic-Pass-123"}).status_code == 200
    ask(a2, "follow-up")
    contents = [m["content"] for m in fake.calls[-1].messages]
    assert contents[0] == "alice-secret-question"
    assert all("bob" not in c for c in contents)


@pytest.mark.parametrize("question, ok", [("", False), ("a", True), ("a" * 2000, True), ("a" * 2001, False),
                                          ("  " + "a" * 2000 + "  ", True), ("   \n\t ", False), ("\u3000", False)])
def test_question_length_boundaries(client, fake, question, ok):
    signup_and_login(client, "hong")
    r = ask(client, question)
    if ok:
        assert r.status_code == 200
    else:
        assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"
        assert fake.calls == []


@pytest.mark.parametrize("body", [{}, {"question": None}, {"question": 123}, {"question": ["a"]},
                                  {"question": "ok", "extra": 1}, "just a string"])
def test_malformed_chat_body(client, fake, body):
    signup_and_login(client, "hong")
    r = client.post("/api/chat", json=body)
    assert r.status_code == 422 and fake.calls == []


def test_invalid_json_chat_body(client, fake):
    signup_and_login(client, "hong")
    r = client.post("/api/chat", content=b'{"question": ', headers={"Content-Type": "application/json"})
    assert r.status_code == 400 and r.json()["error"]["code"] == "BAD_REQUEST"
    assert fake.calls == []


@pytest.mark.parametrize(
    "error, status, code",
    [(AIProviderError("x"), 502, "AI_API_ERROR"), (AIRateLimitError("x"), 503, "AI_RATE_LIMIT"),
     (AITimeoutError("x"), 504, "AI_TIMEOUT")],
)
def test_ai_failures_are_not_stored_and_service_recovers(client, fake, tmp_path, error, status, code):
    signup_and_login(client, "hong")
    fake.script.append(error)
    r = ask(client, "will fail")
    assert r.status_code == status
    assert r.json() == {"success": False, "data": None, "error": {"code": code, "message": r.json()["error"]["message"]}}
    assert chat_count(tmp_path) == 0
    assert ask(client, "next").status_code == 200
    assert fake.calls[-1].messages == [{"role": "user", "content": "next"}]  # failure never used as context


def test_unexpected_provider_exception_is_internal_error(client, fake, tmp_path):
    signup_and_login(client, "hong")
    fake.script.append(None)
    fake.responder = lambda s, m: (_ for _ in ()).throw(RuntimeError("provider secret detail"))
    r = ask(client, "boom")
    assert r.status_code == 500 and r.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "provider secret detail" not in r.text and "Traceback" not in r.text
    assert chat_count(tmp_path) == 0


def test_db_save_failure_returns_db_error(client, app, tmp_path, monkeypatch):
    signup_and_login(client, "hong")
    repo = app.state.services.repository

    def broken(*args, **kwargs):
        raise DatabaseError("simulated commit failure")

    monkeypatch.setattr(repo, "save_chat", broken)
    r = ask(client, "q")
    assert r.status_code == 500 and r.json()["error"]["code"] == "DB_ERROR"
    assert chat_count(tmp_path) == 0


def test_db_read_failure_returns_db_error_without_ai_call(client, app, fake, monkeypatch):
    signup_and_login(client, "hong")
    monkeypatch.setattr(app.state.services.repository, "get_recent_chats",
                        lambda *a, **k: (_ for _ in ()).throw(DatabaseError("read")))
    r = ask(client, "q")
    assert r.status_code == 500 and r.json()["error"]["code"] == "DB_ERROR"
    assert fake.calls == []


def test_real_constraint_failure_on_commit_is_db_error(client, app, tmp_path):
    """A real SQLite failure (UNIQUE request_id) rolls back and maps to DB_ERROR."""
    signup_and_login(client, "hong")
    r1 = ask(client, "first")
    repo = app.state.services.repository
    with pytest.raises(DatabaseError):
        repo.save_chat(1, "dup", "dup", r1.headers["x-request-id"])
    assert chat_count(tmp_path) == 1


def test_answer_rendered_as_data_not_markup(client, fake):
    signup_and_login(client, "hong")
    fake.script.append("<script>alert(1)</script>")
    r = ask(client, "'; DROP TABLE chats; --")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/json")
    assert r.json()["data"]["question"] == "'; DROP TABLE chats; --"
    assert ask(client, "still works").status_code == 200


@pytest.mark.parametrize("raw", [rb"\u0000abc", rb"abc\u0000", rb"a\ud800", rb"\udfff"])
def test_unstorable_question_rejected_before_ai_call(client, fake, tmp_path, raw):
    signup_and_login(client, "hong")
    body = b'{"question": "' + raw + b'"}'  # JSON escapes: NUL / lone surrogates
    r = client.post("/api/chat", content=body, headers={"Content-Type": "application/json"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"
    assert fake.calls == [] and chat_count(tmp_path) == 0


@pytest.mark.parametrize("answer", ["\u0000answer", "bad\ud800"])
def test_unstorable_answer_is_ai_api_error_not_db_error(client, fake, tmp_path, answer):
    signup_and_login(client, "hong")
    fake.script.append(answer)
    r = ask(client, "q")
    assert r.status_code == 502 and r.json()["error"]["code"] == "AI_API_ERROR"
    assert chat_count(tmp_path) == 0


def test_validation_message_does_not_echo_client_keys(client):
    signup_and_login(client, "hong")
    r = client.post("/api/chat", json={"question": "hi", "<img src=x onerror=alert(1)>": 1})
    assert r.status_code == 422 and "<img" not in r.text
