"""SYS01 (API level) and DB05: real uvicorn process, real HTTP, file SQLite, fake AI.

Browser-driven E2E through NGINX is covered separately by the Docker procedure.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

from tests.conftest import BACKEND_CONFIG, ROOT, is_uuid

pytestmark = pytest.mark.system


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(db: Path, port: int, log: Path) -> subprocess.Popen:
    env = {
        **{k: v for k, v in os.environ.items() if not k.startswith(("AI_", "ANTHROPIC"))},
        "APP_ENV": "local",
        "APP_ORIGIN": f"http://127.0.0.1:{port}",
        "DATABASE_URL": f"sqlite:///{db}",
        "CHATBOT_PROFILE": "general",
        "CHATBOT_CONFIG_DIR": str(BACKEND_CONFIG),
        "AI_PROVIDER": "fake",
        "COOKIE_SECURE": "false",
    }
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:create_app_from_env", "--factory",
         "--host", "127.0.0.1", "--port", str(port), "--no-access-log"],
        cwd=ROOT / "backend", env=env, stdout=log.open("ab"), stderr=subprocess.STDOUT,
    )
    deadline = time.time() + 20
    while time.time() < deadline:
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=1).status_code == 200:
                return proc
        except httpx.HTTPError:
            time.sleep(0.2)
    proc.kill()
    raise RuntimeError(log.read_text())


def stop(proc: subprocess.Popen) -> None:
    proc.terminate()
    proc.wait(timeout=10)


def test_full_journey_and_restart_persistence(tmp_path):
    db, log, port = tmp_path / "live.db", tmp_path / "server.log", free_port()
    base = f"http://127.0.0.1:{port}"
    origin = {"Origin": base}
    proc = start_server(db, port, log)
    try:
        with httpx.Client(base_url=base, headers=origin) as c:
            assert c.post("/api/auth/register", json={"username": "journey", "password": "Synthetic-Pass-123"}).status_code == 201
            assert c.post("/api/auth/login", json={"username": "journey", "password": "Synthetic-Pass-123"}).status_code == 200
            first = c.post("/api/chat", json={"question": "What is FastAPI?"})
            assert first.status_code == 200 and is_uuid(first.headers["x-request-id"])
            second = c.post("/api/chat", json={"question": "What did I just ask?"})
            assert "(context pairs: 1)" in second.json()["data"]["answer"]
            assert len(c.get("/api/me/chats").json()["data"]["items"]) == 2
            assert c.post("/api/auth/logout").status_code == 200
            assert c.get("/api/auth/me").status_code == 401
    finally:
        stop(proc)

    proc = start_server(db, port, log)  # restart with the same database file
    try:
        with httpx.Client(base_url=base, headers=origin) as c:
            assert c.post("/api/auth/login", json={"username": "journey", "password": "Synthetic-Pass-123"}).status_code == 200
            items = c.get("/api/me/chats").json()["data"]["items"]
            assert [i["question"] for i in items] == ["What did I just ask?", "What is FastAPI?"]
    finally:
        stop(proc)

    output = log.read_text()
    assert '"event":"startup_validated"' in output and '"event":"request_completed"' in output
    for secret in ("Synthetic-Pass-123", "What is FastAPI?", "session_id="):
        assert secret not in output


def test_server_refuses_to_start_with_invalid_profile(tmp_path):
    env = {**os.environ, "APP_ORIGIN": "http://127.0.0.1:1", "DATABASE_URL": f"sqlite:///{tmp_path / 'x.db'}",
           "CHATBOT_PROFILE": "codyssey", "CHATBOT_CONFIG_DIR": str(BACKEND_CONFIG), "AI_PROVIDER": "fake"}
    result = subprocess.run(
        [sys.executable, "-m", "uvicorn", "app.main:create_app_from_env", "--factory", "--port", str(free_port())],
        cwd=ROOT / "backend", env=env, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode != 0
    assert not (tmp_path / "x.db").exists()
