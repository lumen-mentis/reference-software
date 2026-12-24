"""FastAPI application factory.

Run locally:  uvicorn app.main:create_app_from_env --factory
"""

from __future__ import annotations

import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.bootstrap.composition import Services, build_services
from app.bootstrap.logging import configure_logging, log_event
from app.bootstrap.middleware import RequestContextMiddleware
from app.bootstrap.settings import Settings
from app.domain.errors import MESSAGES, AppError, ErrorCode
from app.routers import auth, chat, health, history
from app.schemas.dto import failure
from chatbot_core import AIProvider

_PUBLIC_FIELDS = frozenset({"username", "password", "question"})


def _error(code: ErrorCode, status: int | None = None, message: str | None = None) -> JSONResponse:
    err = AppError(code, message)
    return JSONResponse(failure(err.code.value, err.message), status_code=status or err.status_code)


def create_app(services: Services, allowed_origins: tuple[str, ...]) -> FastAPI:
    # No interactive docs or schema endpoints: the 7 contract operations only.
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.services = services

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(failure(exc.code.value, exc.message), status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = exc.errors()
        if any(e.get("type") == "json_invalid" for e in errors):
            return _error(ErrorCode.BAD_REQUEST)
        # Only echo known contract field names, never client-supplied keys.
        fields = sorted(
            {str(e["loc"][1]) for e in errors
             if len(e.get("loc", ())) > 1 and e["loc"][0] == "body" and e["loc"][1] in _PUBLIC_FIELDS}
        )
        message = MESSAGES[ErrorCode.VALIDATION_ERROR]
        if fields:
            message = f"{message[:-1]}: {', '.join(fields)}"
        return _error(ErrorCode.VALIDATION_ERROR, message=message)

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        # Unknown paths/methods are outside the contract; keep the envelope.
        return _error(ErrorCode.BAD_REQUEST, status=exc.status_code)

    for module in (auth, chat, history, health):
        app.include_router(module.router)
    app.add_middleware(RequestContextMiddleware, allowed_origins=allowed_origins)
    return app


def create_app_from_settings(settings: Settings, provider: AIProvider | None = None) -> FastAPI:
    services = build_services(settings, provider)
    log_event(
        "startup_validated",
        app_env=settings.app_env,
        profile_id=services.policy.profile_id,
        profile_version=services.policy.version,
        ai_provider=settings.ai_provider,
        ai_model=settings.ai_model or None,
    )
    return create_app(services, settings.allowed_origins)


def create_app_from_env() -> FastAPI:
    configure_logging(os.environ.get("LOG_LEVEL", "INFO"))
    try:
        settings = Settings.from_env(os.environ)
    except Exception as exc:
        log_event("startup_failed", level="CRITICAL", exception_type=type(exc).__name__, reason=str(exc))
        raise
    configure_logging(settings.log_level)
    try:
        return create_app_from_settings(settings)
    except Exception as exc:
        log_event("startup_failed", level="CRITICAL", exception_type=type(exc).__name__)
        raise
