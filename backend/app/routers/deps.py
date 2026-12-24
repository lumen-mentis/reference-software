"""Shared FastAPI dependencies."""

from __future__ import annotations

from fastapi import Request

from app.domain.records import UserRecord

SESSION_COOKIE = "session_id"


def request_id(request: Request) -> str:
    return request.state.request_id


def current_user(request: Request) -> UserRecord:
    """Authenticate from the session cookie only; never from request bodies."""
    services = request.app.state.services
    user = services.auth.authenticate(request.cookies.get(SESSION_COOKIE))
    request.state.user_id = user.id
    return user
