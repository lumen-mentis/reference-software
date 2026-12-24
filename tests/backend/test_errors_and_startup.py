"""ERR04/ERR05 envelope details, settings and startup validation (PF02)."""

from __future__ import annotations

import shutil

import pytest
from fastapi.testclient import TestClient

from app.bootstrap.settings import ConfigurationError, Settings
from app.main import create_app_from_settings
from tests.conftest import BACKEND_CONFIG, ORIGIN, base_env, is_uuid, make_settings


def test_every_response_has_unique_uuid_request_id(client):
    ids = set()
    for method, path in [("GET", "/api/health"), ("GET", "/api/auth/me"), ("GET", "/api/nope"),
                         ("DELETE", "/api/health"), ("POST", "/api/chat")]:
        r = client.request(method, path)
        assert is_uuid(r.headers.get("x-request-id"))
        ids.add(r.headers["x-request-id"])
        assert r.headers["content-type"].startswith("application/json")
    assert len(ids) == 5


def test_unknown_route_and_method_keep_envelope(client):
    r = client.get("/api/does-not-exist")
    assert r.status_code == 404 and r.json()["success"] is False and r.json()["data"] is None
    r = client.put("/api/health")
    assert r.status_code == 405 and r.json()["error"]["code"] == "BAD_REQUEST"


def test_no_docs_or_openapi_endpoints(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_unhandled_exception_returns_internal_error(app, monkeypatch):
    monkeypatch.setattr(app.state.services.history, "list_chats",
                        lambda *a: (_ for _ in ()).throw(RuntimeError("internal detail /secret/path")))
    with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as c:
        c.post("/api/auth/register", json={"username": "hong", "password": "Synthetic-Pass-123"})
        c.post("/api/auth/login", json={"username": "hong", "password": "Synthetic-Pass-123"})
        r = c.get("/api/me/chats")
    assert r.status_code == 500
    assert r.json() == {"success": False, "data": None, "error": {"code": "INTERNAL_ERROR", "message": "서버 내부 오류가 발생했습니다."}}
    assert "secret" not in r.text and is_uuid(r.headers["x-request-id"])


@pytest.mark.parametrize("missing", ["APP_ORIGIN", "DATABASE_URL", "CHATBOT_PROFILE", "AI_PROVIDER"])
def test_missing_required_settings_fail(tmp_path, missing):
    env = base_env(tmp_path)
    env.pop(missing)
    with pytest.raises(ConfigurationError, match=missing):
        Settings.from_env(env)


@pytest.mark.parametrize(
    "overrides",
    [
        {"APP_ENV": "staging"},
        {"APP_ORIGIN": "testserver"},
        {"APP_ORIGIN": "http://host/path"},
        {"DATABASE_URL": "postgres://x"},
        {"DATABASE_URL": "sqlite:///:memory:"},
        {"AI_PROVIDER": "openai"},
        {"AI_PROVIDER": "anthropic"},  # no key / model
        {"AI_PROVIDER": "anthropic", "AI_API_KEY": "k", "AI_MODEL": "Bad Model!"},
        {"AI_TIMEOUT_SECONDS": "0"},
        {"AI_TIMEOUT_SECONDS": "abc"},
        {"AI_MAX_OUTPUT_TOKENS": "0"},
        {"AI_EFFORT": "extreme"},
        {"COOKIE_SECURE": "maybe"},
        {"APP_ENV": "production", "AI_PROVIDER": "fake", "APP_ORIGIN": "https://example.test"},
        {"APP_ENV": "production", "AI_PROVIDER": "anthropic", "AI_API_KEY": "k", "AI_MODEL": "claude-opus-5-5",
         "APP_ORIGIN": "http://example.test", "COOKIE_SECURE": "true"},
        {"APP_ENV": "production", "AI_PROVIDER": "anthropic", "AI_API_KEY": "k", "AI_MODEL": "claude-opus-5-5",
         "APP_ORIGIN": "https://example.test", "COOKIE_SECURE": "false"},
    ],
)
def test_invalid_settings_fail(tmp_path, overrides):
    with pytest.raises(ConfigurationError):
        Settings.from_env(base_env(tmp_path, **overrides))


def test_configuration_error_never_echoes_secret_values(tmp_path):
    secret = "sk-ant-SYNTHETIC-SECRET-VALUE"
    with pytest.raises(ConfigurationError) as info:
        Settings.from_env(base_env(tmp_path, AI_PROVIDER="anthropic", AI_API_KEY=secret, AI_MODEL="Bad Model!"))
    assert secret not in str(info.value)
    ok = Settings.from_env(base_env(tmp_path, AI_PROVIDER="anthropic", AI_API_KEY=secret, AI_MODEL="claude-opus-5-5"))
    assert secret not in repr(ok)


@pytest.mark.parametrize(
    "raw, expected",
    [("http://localhost:80", "http://localhost"), ("https://Chat.Example.test:443", "https://chat.example.test"),
     ("http://localhost:5173/", "http://localhost:5173"), ("http://[::1]:8080", "http://[::1]:8080")],
)
def test_origin_normalization(tmp_path, raw, expected):
    assert Settings.from_env(base_env(tmp_path, APP_ORIGIN=raw)).allowed_origins == (expected,)


def test_ai_timeout_capped_below_proxy_timeout(tmp_path):
    assert Settings.from_env(base_env(tmp_path, AI_TIMEOUT_SECONDS="80")).ai_timeout_seconds == 80
    with pytest.raises(ConfigurationError):
        Settings.from_env(base_env(tmp_path, AI_TIMEOUT_SECONDS="81"))


def test_settings_error_logged_as_startup_failed(monkeypatch, capsys):
    import logging

    from app.main import create_app_from_env

    root = logging.getLogger()
    saved = (root.handlers[:], root.level)
    monkeypatch.delenv("APP_ORIGIN", raising=False)
    monkeypatch.setenv("AI_API_KEY", "sk-ant-SYNTHETIC-SHOULD-NOT-APPEAR")
    try:
        with pytest.raises(ConfigurationError):
            create_app_from_env()
    finally:
        root.handlers, root.level = saved[0], saved[1]
    out = capsys.readouterr().out
    assert '"event":"startup_failed"' in out and "APP_ORIGIN is required" in out
    assert "SHOULD-NOT-APPEAR" not in out


def test_valid_production_settings(tmp_path):
    s = Settings.from_env(base_env(tmp_path, APP_ENV="production", AI_PROVIDER="anthropic", AI_API_KEY="k",
                                   AI_MODEL="claude-opus-5-5", APP_ORIGIN="https://chat.example.test",
                                   COOKIE_SECURE="true"))
    assert s.allowed_origins == ("https://chat.example.test",) and s.cookie_secure


@pytest.mark.parametrize("profile", ["codyssey", "unknown", "../general", "GENERAL"])
def test_unapproved_profile_blocks_startup(tmp_path, fake, profile):
    with pytest.raises(ConfigurationError):
        create_app_from_settings(make_settings(tmp_path, CHATBOT_PROFILE=profile), provider=fake)


def copy_config(tmp_path):
    dest = tmp_path / "config"
    shutil.copytree(BACKEND_CONFIG, dest)
    return dest


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: (d / "profiles/general/system-prompt.md").write_text("   "),
        lambda d: (d / "profiles/general/system-prompt.md").unlink(),
        lambda d: (d / "profiles/general/profile.yaml").write_text(
            (d / "profiles/general/profile.yaml").read_text().replace("default_window: 5", "default_window: 6")),
        lambda d: (d / "application.yaml").write_text("profiles:\n  root: ../..\n  allowed: [general]\n"),
        lambda d: (d / "application.yaml").write_text("profiles:\n  root: profiles\n  allowed: [general]\nextra: 1\n"),
        lambda d: (d / "application.yaml").write_text("profiles:\n  root: profiles\n  allowed: []\n"),
        lambda d: (d / "application.yaml").unlink(),
    ],
)
def test_invalid_profile_configuration_blocks_startup(tmp_path, fake, mutate):
    config = copy_config(tmp_path)
    mutate(config)
    with pytest.raises(ConfigurationError):
        create_app_from_settings(make_settings(tmp_path, CHATBOT_CONFIG_DIR=str(config)), provider=fake)
