"""LOG01–LOG03 and redaction (integration)."""

from __future__ import annotations

import pytest

from app.bootstrap.logging import REDACTED, build_event
from app.domain.errors import DatabaseError
from chatbot_core import AITimeoutError
from tests.conftest import PASSWORD, ask, signup_and_login


def test_success_event_sequence_shares_request_id(client, events, tmp_path):
    import sqlite3

    signup_and_login(client, "hong")
    r = ask(client, "hello")
    rid = r.headers["x-request-id"]
    assert events.names(rid) == ["request_received", "ai_call_start", "ai_call_success",
                                 "db_save_success", "request_completed"]
    evs = {e["event"]: e for e in events.events(rid)}
    assert evs["request_received"]["path"] == "/api/chat" and evs["request_received"]["method"] == "POST"
    assert evs["ai_call_start"]["user_id"] == 1
    assert isinstance(evs["ai_call_success"]["latency_ms"], int)
    assert evs["db_save_success"]["chat_id"] == r.json()["data"]["chat_id"]
    assert evs["request_completed"]["status"] == 200
    stored = sqlite3.connect(tmp_path / "test.db").execute("SELECT request_id FROM chats").fetchone()[0]
    assert stored == rid


def test_timeout_logs_only_executed_steps(client, fake, events):
    signup_and_login(client, "hong")
    fake.script.append(AITimeoutError("t"))
    rid = ask(client, "q").headers["x-request-id"]
    assert events.names(rid) == ["request_received", "ai_call_start", "ai_timeout", "request_completed"]
    assert events.events(rid)[2]["error_code"] == "AI_TIMEOUT"


def test_db_failure_logged_after_ai_success(client, app, events, monkeypatch):
    signup_and_login(client, "hong")
    monkeypatch.setattr(app.state.services.repository, "save_chat",
                        lambda *a, **k: (_ for _ in ()).throw(DatabaseError("x")))
    rid = ask(client, "q").headers["x-request-id"]
    names = events.names(rid)
    assert names == ["request_received", "ai_call_start", "ai_call_success", "db_save_failed", "request_completed"]
    assert events.events(rid)[3]["error_code"] == "DB_ERROR"


@pytest.mark.parametrize("setup", ["unauthenticated", "invalid"])
def test_rejected_requests_have_no_ai_or_db_events(client, events, setup):
    if setup == "invalid":
        signup_and_login(client, "hong")
    r = ask(client, "" if setup == "invalid" else "q")
    names = events.names(r.headers["x-request-id"])
    assert names == ["request_received", "request_completed"]


def test_sensitive_values_never_logged(client, fake, events, app):
    question = "SYNTH-QUESTION-TEXT-7731"
    answer = "SYNTH-ANSWER-TEXT-9921"
    fake.script.append(answer)
    signup_and_login(client, "hong")
    token = client.cookies.get("session_id")
    ask(client, question)
    client.get("/api/me/chats")
    output = events.formatted()
    for secret in (PASSWORD, token, question, answer, "$argon2id$"):
        assert secret not in output
    for line in app.state.services.policy.system_prompt.splitlines():
        if len(line.strip()) > 20:
            assert line.strip() not in output


def test_unknown_detail_fields_are_redacted():
    event = build_event("x", request_id="r", password="p", question="q", path="/api/chat")
    assert event["password"] == REDACTED and event["question"] == REDACTED and event["path"] == "/api/chat"
