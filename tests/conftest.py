"""Shared fixtures: isolated temp SQLite, deterministic fake AI, real auth."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.bootstrap.logging import EVENT_LOGGER, JsonEventFormatter
from app.bootstrap.settings import Settings
from app.main import create_app_from_settings
from chatbot_core.providers.fake import FakeProvider

ROOT = Path(__file__).resolve().parents[1]
BACKEND_CONFIG = ROOT / "backend" / "config"
ORIGIN = "http://testserver"
PASSWORD = "Synthetic-Pass-123"


def base_env(tmp_path: Path, **overrides: str) -> dict[str, str]:
    env = {
        "APP_ENV": "test",
        "APP_ORIGIN": ORIGIN,
        "DATABASE_URL": f"sqlite:///{tmp_path / 'test.db'}",
        "CHATBOT_PROFILE": "general",
        "CHATBOT_CONFIG_DIR": str(BACKEND_CONFIG),
        "AI_PROVIDER": "fake",
        "COOKIE_SECURE": "false",
    }
    env.update(overrides)
    return env


def make_settings(tmp_path: Path, **overrides: str) -> Settings:
    return Settings.from_env(base_env(tmp_path, **overrides))


@pytest.fixture
def fake() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def app(tmp_path: Path, fake: FakeProvider):
    return create_app_from_settings(make_settings(tmp_path), provider=fake)


@pytest.fixture
def client_factory(app) -> Iterator[Callable[[], TestClient]]:
    clients: list[TestClient] = []

    def make() -> TestClient:
        c = TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN})
        clients.append(c)
        return c

    yield make
    for c in clients:
        c.close()


@pytest.fixture
def client(client_factory) -> TestClient:
    return client_factory()


def register(client: TestClient, username: str, password: str = PASSWORD):
    return client.post("/api/auth/register", json={"username": username, "password": password})


def login(client: TestClient, username: str, password: str = PASSWORD):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def signup_and_login(client: TestClient, username: str, password: str = PASSWORD) -> dict[str, Any]:
    assert register(client, username, password).status_code == 201
    response = login(client, username, password)
    assert response.status_code == 200
    return response.json()["data"]


def ask(client: TestClient, question: str):
    return client.post("/api/chat", json={"question": question})


def is_uuid(value: str | None) -> bool:
    try:
        return value is not None and str(uuid.UUID(value)) == value
    except ValueError:
        return False


class EventCapture:
    def __init__(self, caplog: pytest.LogCaptureFixture) -> None:
        self._caplog = caplog
        caplog.set_level(logging.DEBUG)

    def events(self, request_id: str | None = None) -> list[dict[str, Any]]:
        out = []
        for record in self._caplog.records:
            payload = getattr(record, "event_payload", None)
            if payload and (request_id is None or payload.get("request_id") == request_id):
                out.append(payload)
        return out

    def names(self, request_id: str) -> list[str]:
        return [e["event"] for e in self.events(request_id)]

    def formatted(self) -> str:
        formatter = JsonEventFormatter()
        return "\n".join(formatter.format(r) for r in self._caplog.records)

    def clear(self) -> None:
        self._caplog.clear()


@pytest.fixture
def events(caplog: pytest.LogCaptureFixture) -> EventCapture:
    assert logging.getLogger(EVENT_LOGGER).propagate
    return EventCapture(caplog)
