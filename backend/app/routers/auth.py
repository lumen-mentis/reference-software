"""API-01..04: register, login, logout, me."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.domain.records import UserRecord
from app.routers.deps import SESSION_COOKIE, current_user
from app.schemas.dto import LoginRequest, RegisterRequest, public_user, registered_user, success
from app.services.auth import SESSION_TTL_SECONDS

router = APIRouter(prefix="/api/auth")


@router.post("/register")
def register(body: RegisterRequest, request: Request) -> JSONResponse:
    user = request.app.state.services.auth.register(body.username, body.password)
    return JSONResponse(success(registered_user(user)), status_code=201)


@router.post("/login")
def login(body: LoginRequest, request: Request) -> JSONResponse:
    services = request.app.state.services
    user, token = services.auth.login(body.username, body.password)
    request.state.user_id = user.id
    response = JSONResponse(success(public_user(user)), status_code=200)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=SESSION_TTL_SECONDS,
        path="/",
        httponly=True,
        secure=services.cookie_secure,
        samesite="lax",
    )
    return response


@router.post("/logout")
def logout(request: Request, user: Annotated[UserRecord, Depends(current_user)]) -> JSONResponse:
    services = request.app.state.services
    services.auth.logout(request.cookies[SESSION_COOKIE])
    response = JSONResponse(success(None), status_code=200)
    response.delete_cookie(
        SESSION_COOKIE, path="/", httponly=True, secure=services.cookie_secure, samesite="lax"
    )
    return response


@router.get("/me")
def me(user: Annotated[UserRecord, Depends(current_user)]) -> JSONResponse:
    return JSONResponse(success(public_user(user)), status_code=200)
