"""ERR05: each of the 7 operations' actual responses conform to the original Path Item schemas."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.domain.errors import DatabaseError
from chatbot_core import AIProviderError, AIRateLimitError, AITimeoutError
from tests.conftest import ORIGIN, PASSWORD, ask, is_uuid, login, register, signup_and_login
from tests.contract.contract import assert_conforms, path_item, schema_validator


def check(method, path, response, expected_status):
    assert response.status_code == expected_status, response.text
    assert_conforms(method, path, response)
    assert is_uuid(response.headers["x-request-id"])


def test_register_contract(client, app):
    check("POST", "/api/auth/register", register(client, "hong"), 201)
    check("POST", "/api/auth/register", register(client, "hong"), 409)
    check("POST", "/api/auth/register", register(client, "x"), 422)
    check("POST", "/api/auth/register", client.post("/api/auth/register", content=b"{", headers={"Content-Type": "application/json"}), 400)
    with TestClient(app, base_url=ORIGIN) as c:
        check("POST", "/api/auth/register", register(c, "abc"), 403)


def test_login_contract(client, app, monkeypatch):
    register(client, "hong")
    check("POST", "/api/auth/login", login(client, "hong"), 200)
    check("POST", "/api/auth/login", login(client, "hong", "Wrong-Pass-1"), 401)
    check("POST", "/api/auth/login", login(client, "h"), 422)
    with TestClient(app, base_url=ORIGIN) as c:
        check("POST", "/api/auth/login", login(c, "hong"), 403)
    monkeypatch.setattr(app.state.services.repository, "get_user_by_username",
                        lambda *a: (_ for _ in ()).throw(DatabaseError("x")))
    check("POST", "/api/auth/login", login(client, "hong"), 500)


def test_logout_and_me_contract(client, app):
    check("GET", "/api/auth/me", client.get("/api/auth/me"), 401)
    check("POST", "/api/auth/logout", client.post("/api/auth/logout"), 401)
    signup_and_login(client, "hong")
    check("GET", "/api/auth/me", client.get("/api/auth/me"), 200)
    with TestClient(app, base_url=ORIGIN, cookies=dict(client.cookies)) as c:
        check("POST", "/api/auth/logout", c.post("/api/auth/logout"), 403)
    check("POST", "/api/auth/logout", client.post("/api/auth/logout"), 200)


@pytest.mark.parametrize("error, status", [(AIProviderError("x"), 502), (AIRateLimitError("x"), 503), (AITimeoutError("x"), 504)])
def test_chat_ai_error_contract(client, fake, error, status):
    signup_and_login(client, "hong")
    fake.script.append(error)
    check("POST", "/api/chat", ask(client, "q"), status)


def test_chat_contract(client, app, monkeypatch):
    check("POST", "/api/chat", ask(client, "q"), 401)
    signup_and_login(client, "hong")
    check("POST", "/api/chat", ask(client, "  hello  "), 200)
    check("POST", "/api/chat", ask(client, "   "), 422)
    check("POST", "/api/chat", client.post("/api/chat", content=b"[", headers={"Content-Type": "application/json"}), 400)
    with TestClient(app, base_url=ORIGIN, cookies=dict(client.cookies)) as c:
        check("POST", "/api/chat", ask(c, "q"), 403)
    monkeypatch.setattr(app.state.services.repository, "save_chat", lambda *a: (_ for _ in ()).throw(DatabaseError("x")))
    check("POST", "/api/chat", ask(client, "q"), 500)


def test_history_contract(client):
    check("GET", "/api/me/chats", client.get("/api/me/chats"), 401)
    signup_and_login(client, "hong")
    check("GET", "/api/me/chats", client.get("/api/me/chats"), 200)
    for i in range(3):
        ask(client, f"q{i}")
    r = client.get("/api/me/chats?limit=2")
    check("GET", "/api/me/chats", r, 200)
    assert r.json()["data"]["next_cursor"] is not None
    check("GET", "/api/me/chats", client.get("/api/me/chats?limit=0"), 422)


def test_health_contract(client):
    check("GET", "/api/health", client.get("/api/health"), 200)


def test_query_and_internal_schemas(client, fake):
    query = schema_validator("schemas/history/chat-history-query.schema.json")
    assert query.is_valid({"limit": 20}) and not query.is_valid({"limit": 0})
    signup_and_login(client, "hong")
    for i in range(7):
        ask(client, f"q{i}")
    context = schema_validator("schemas/internal/ai/ai-context.schema.json")
    for call in fake.calls:
        assert context.is_valid(call.messages)
    assert len(fake.calls[-1].messages) == 11


def test_request_schemas_agree_with_server_validation(client):
    """Spot-check that bodies the original request schema rejects, the server rejects too."""
    register_schema = schema_validator("schemas/auth/register-request.schema.json")
    for body in ({"username": "ab", "password": PASSWORD}, {"username": "abc", "password": "short"},
                 {"username": "abc", "password": PASSWORD, "x": 1}):
        assert not register_schema.is_valid(body)
        assert client.post("/api/auth/register", json=body).status_code == 422
    chat_schema = schema_validator("schemas/chat/chat-request.schema.json")
    signup_and_login(client, "hong")
    for body in ({"question": "   "}, {"question": "a" * 2001}, {}):
        assert not chat_schema.is_valid(body)
        assert client.post("/api/chat", json=body).status_code == 422


def test_logout_and_get_operations_have_no_request_body():
    for method, path in [("POST", "/api/auth/logout"), ("GET", "/api/auth/me"), ("GET", "/api/me/chats"), ("GET", "/api/health")]:
        _, op = path_item(method, path)
        assert "requestBody" not in op
