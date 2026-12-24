"""AUTH01–AUTH06, SEC01–SEC03 (integration, real cookie auth)."""

from __future__ import annotations

import sqlite3
import threading

import pytest
from fastapi.testclient import TestClient

from app.main import create_app_from_settings
from app.services.auth import hash_token
from tests.conftest import ORIGIN, PASSWORD, ask, login, make_settings, register, signup_and_login


def test_register_returns_public_fields_only_and_no_session(client):
    r = register(client, "hong")
    assert r.status_code == 201
    body = r.json()
    assert body["success"] is True and body["error"] is None
    assert set(body["data"]) == {"user_id", "username", "created_at"}
    assert body["data"]["created_at"].endswith("Z")
    assert "set-cookie" not in r.headers
    assert PASSWORD not in r.text
    assert client.get("/api/auth/me").status_code == 401  # separate login required


def test_duplicate_username_409_and_case_sensitive(client):
    assert register(client, "hong").status_code == 201
    r = register(client, "hong")
    assert r.status_code == 409 and r.json()["error"]["code"] == "USERNAME_EXISTS"
    assert register(client, "Hong").status_code == 201


def test_concurrent_duplicate_registration_stores_one(app, tmp_path):
    results: list[int] = []
    barrier = threading.Barrier(8)

    def worker():
        with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as c:
            barrier.wait()
            results.append(register(c, "racer").status_code)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(results) == [201] + [409] * 7
    con = sqlite3.connect(tmp_path / "test.db")
    assert con.execute("SELECT count(*) FROM users WHERE username='racer'").fetchone()[0] == 1


@pytest.mark.parametrize(
    "username, password, ok",
    [
        ("ab", PASSWORD, False), ("abc", PASSWORD, True), ("a" * 30, PASSWORD, True), ("a" * 31, PASSWORD, False),
        ("bad-name", PASSWORD, False), ("한글이름", PASSWORD, False), ("abc", "x" * 7, False),
        ("abc", "x" * 8, True), ("abc", "x" * 128, True), ("abc", "x" * 129, False), ("abc", "  spaced  ", True),
    ],
)
def test_register_input_boundaries(client, username, password, ok):
    r = register(client, username, password)
    if ok:
        assert r.status_code == 201
    else:
        assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize(
    "body",
    [{}, {"username": "abc"}, {"username": "abc", "password": 12345678}, {"username": 123, "password": PASSWORD},
     {"username": "abc", "password": PASSWORD, "user_id": 1}, ["abc"]],
)
def test_register_rejects_malformed_bodies(client, body):
    r = client.post("/api/auth/register", json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"


def test_invalid_json_is_bad_request(client):
    r = client.post("/api/auth/register", content=b"{not json", headers={"Content-Type": "application/json"})
    assert r.status_code == 400 and r.json()["error"]["code"] == "BAD_REQUEST"


def test_password_is_not_trimmed(client):
    register(client, "spacey", "  secret-pass  ")
    assert login(client, "spacey", "secret-pass").status_code == 401
    assert login(client, "spacey", "  secret-pass  ").status_code == 200


def test_login_sets_cookie_and_hides_token(client):
    register(client, "hong")
    r = login(client, "hong")
    assert r.status_code == 200
    assert r.json() == {"success": True, "data": {"user_id": 1, "username": "hong"}, "error": None}
    cookie = r.headers["set-cookie"]
    token = cookie.split(";")[0].split("=", 1)[1]
    assert len(token) >= 40 and token not in r.text
    attrs = {a.strip().lower() for a in cookie.split(";")[1:]}
    assert {"httponly", "max-age=86400", "path=/", "samesite=lax"} <= attrs
    assert "secure" not in attrs  # local http test configuration


def test_secure_cookie_in_secure_mode(tmp_path, fake):
    app = create_app_from_settings(make_settings(tmp_path, COOKIE_SECURE="true"), provider=fake)
    with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as c:
        register(c, "hong")
        cookie = login(c, "hong").headers["set-cookie"].lower()
    assert "; secure" in cookie and "httponly" in cookie and "samesite=lax" in cookie and "max-age=86400" in cookie


def test_session_token_stored_only_as_hash(client, tmp_path):
    register(client, "hong")
    token = login(client, "hong").headers["set-cookie"].split(";")[0].split("=", 1)[1]
    con = sqlite3.connect(tmp_path / "test.db")
    rows = con.execute("SELECT token_hash FROM sessions").fetchall()
    assert rows == [(hash_token(token),)]
    pw = con.execute("SELECT password_hash FROM users").fetchone()[0]
    assert pw.startswith("$argon2id$") and PASSWORD not in pw


def test_invalid_credentials_are_uniform(client):
    register(client, "hong")
    wrong = login(client, "hong", "Wrong-Pass-123")
    unknown = login(client, "nobody", PASSWORD)
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()
    assert wrong.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert "set-cookie" not in wrong.headers


def test_me_logout_and_cookie_reuse(client):
    signup_and_login(client, "hong")
    old_cookie = client.cookies.get("session_id")
    me = client.get("/api/auth/me")
    assert me.json()["data"] == {"user_id": 1, "username": "hong"}
    r = client.post("/api/auth/logout")
    assert r.status_code == 200 and r.json() == {"success": True, "data": None, "error": None}
    expire = r.headers["set-cookie"].lower()
    assert "session_id=" in expire and "max-age=0" in expire and "path=/" in expire
    assert client.get("/api/auth/me").status_code == 401
    client.cookies.set("session_id", old_cookie)
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/logout").status_code == 401


def test_logout_needs_no_body(client):
    signup_and_login(client, "hong")
    r = client.post("/api/auth/logout")  # no JSON body at all
    assert r.status_code == 200


@pytest.mark.parametrize("cookie", [None, "", "tampered-token", "x" * 300])
@pytest.mark.parametrize(
    "method, path", [("GET", "/api/auth/me"), ("POST", "/api/chat"), ("GET", "/api/me/chats"), ("POST", "/api/auth/logout")]
)
def test_protected_endpoints_reject_missing_or_invalid_session(client, fake, cookie, method, path):
    if cookie is not None:
        client.cookies.set("session_id", cookie)
    kwargs = {"json": {"question": "hi"}} if path == "/api/chat" else {}
    r = client.request(method, path, **kwargs)
    assert r.status_code == 401 and r.json()["error"]["code"] == "UNAUTHORIZED"
    assert fake.calls == []


def test_expired_session_is_rejected_and_removed(client, tmp_path):
    signup_and_login(client, "hong")
    con = sqlite3.connect(tmp_path / "test.db")
    con.execute("UPDATE sessions SET expires_at = '2000-01-01T00:00:00Z'")
    con.commit()
    assert client.get("/api/auth/me").status_code == 401
    assert con.execute("SELECT count(*) FROM sessions").fetchone()[0] == 0


def test_unauthenticated_chat_with_bad_body_is_401_not_422(client, fake):
    r = client.post("/api/chat", json={"question": ""})
    assert r.status_code == 401 and fake.calls == []


@pytest.mark.parametrize(
    "headers",
    [{}, {"Origin": "http://evil.example"}, {"Origin": "null"}, {"Origin": "http://testserver.evil.example"}],
)
@pytest.mark.parametrize("path", ["/api/auth/register", "/api/auth/login", "/api/auth/logout", "/api/chat"])
def test_post_requires_allowed_origin(app, fake, headers, path):
    with TestClient(app, base_url=ORIGIN) as c:
        r = c.post(path, json={"username": "abc", "password": PASSWORD}, headers=headers)
    assert r.status_code == 403
    assert r.json() == {"success": False, "data": None, "error": {"code": "FORBIDDEN", "message": "허용되지 않은 요청입니다."}}
    assert fake.calls == []


def test_get_does_not_require_origin(app):
    with TestClient(app, base_url=ORIGIN) as c:
        assert c.get("/api/health").status_code == 200


def test_identity_comes_from_session_not_body(client_factory, fake):
    a, b = client_factory(), client_factory()
    signup_and_login(a, "alice")
    bob = signup_and_login(b, "bob")
    r = a.post("/api/chat", json={"question": "hi", "user_id": bob["user_id"]})
    assert r.status_code == 422  # user_id is not an accepted field
    assert ask(a, "hi").status_code == 200
    assert b.get("/api/me/chats").json()["data"]["items"] == []
