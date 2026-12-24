"""Request context ASGI middleware.

For every HTTP request: generate a UUID request ID, log request_received,
enforce the POST Origin allowlist (403 FORBIDDEN, missing Origin included),
add ``X-Request-ID`` to every response, convert unhandled exceptions to the
INTERNAL_ERROR envelope, and log request_completed.
"""

from __future__ import annotations

import json
import time
import uuid
from collections.abc import Iterable

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.bootstrap.logging import log_event
from app.domain.errors import MESSAGES, ErrorCode
from app.schemas.dto import failure

_UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _json_body(code: ErrorCode) -> bytes:
    return json.dumps(failure(code.value, MESSAGES[code]), ensure_ascii=False).encode("utf-8")


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp, allowed_origins: Iterable[str]) -> None:
        self.app = app
        self.allowed_origins = frozenset(o.lower() for o in allowed_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid.uuid4())
        state = scope.setdefault("state", {})
        state["request_id"] = request_id
        method = scope.get("method", "")
        path = scope.get("path", "")
        started = time.perf_counter()
        status_holder = {"status": 500, "started": False}
        log_event("request_received", request_id=request_id, path=path, method=method)

        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                status_holder["status"] = message["status"]
                status_holder["started"] = True
                headers = [
                    (k, v) for k, v in message.get("headers", []) if k.lower() != b"x-request-id"
                ]
                headers.append((b"x-request-id", request_id.encode("ascii")))
                message = {**message, "headers": headers}
            await send(message)

        async def send_error(status: int, code: ErrorCode) -> None:
            body = _json_body(code)
            await send_wrapper(
                {
                    "type": "http.response.start",
                    "status": status,
                    "headers": [
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(body)).encode("ascii")),
                    ],
                }
            )
            await send_wrapper({"type": "http.response.body", "body": body})

        try:
            if method in _UNSAFE_METHODS and not self._origin_allowed(scope):
                await send_error(403, ErrorCode.FORBIDDEN)
            else:
                await self.app(scope, receive, send_wrapper)
        except Exception as exc:  # noqa: BLE001 - last-resort envelope
            log_event("unhandled_exception", level="ERROR", request_id=request_id,
                      exception_type=type(exc).__name__)
            if not status_holder["started"]:
                await send_error(500, ErrorCode.INTERNAL_ERROR)
        finally:
            latency_ms = int((time.perf_counter() - started) * 1000)
            log_event("request_completed", request_id=request_id, user_id=state.get("user_id"),
                      status=status_holder["status"], latency_ms=latency_ms)

    def _origin_allowed(self, scope: Scope) -> bool:
        origins = [v for k, v in scope.get("headers", []) if k == b"origin"]
        if len(origins) != 1:
            return False
        try:
            origin = origins[0].decode("ascii").strip().lower()
        except UnicodeDecodeError:
            return False
        return origin in self.allowed_origins
