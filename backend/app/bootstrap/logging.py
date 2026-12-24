"""Structured, redacted operational event logging (internal/logging.md).

Events are emitted as single-line JSON on the ``app.events`` logger. Only an
allowlist of detail fields is serialized; anything else is replaced with
``[REDACTED]`` so that passwords, API keys, session tokens, question/answer
text or upstream error bodies cannot reach operational logs by accident.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

EVENT_LOGGER = "app.events"
REDACTED = "[REDACTED]"

ALLOWED_DETAIL_FIELDS = frozenset(
    {
        "path",
        "method",
        "status",
        "latency_ms",
        "error_code",
        "chat_id",
        "profile_id",
        "profile_version",
        "ai_provider",
        "ai_model",
        "app_env",
        "reason",
        "exception_type",
    }
)

_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
_logger = logging.getLogger(EVENT_LOGGER)


def _safe_value(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value[:200]
    return REDACTED


def build_event(
    event: str,
    *,
    request_id: str | None = None,
    user_id: int | None = None,
    **details: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"event": event}
    if request_id is not None:
        payload["request_id"] = request_id
    if user_id is not None:
        payload["user_id"] = user_id
    for key, value in details.items():
        payload[key] = _safe_value(value) if key in ALLOWED_DETAIL_FIELDS else REDACTED
    return payload


def log_event(
    event: str,
    *,
    level: str = "INFO",
    request_id: str | None = None,
    user_id: int | None = None,
    **details: Any,
) -> None:
    """Contract logging function: ``log_event(event, *, level, request_id, user_id, **details)``."""
    payload = build_event(event, request_id=request_id, user_id=user_id, **details)
    numeric = getattr(logging, level.upper(), logging.INFO) if level.upper() in _LEVELS else logging.INFO
    _logger.log(numeric, event, extra={"event_payload": payload})


class JsonEventFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = getattr(record, "event_payload", None)
        if payload is None:
            # Third-party records: keep only logger name, level and a bounded message.
            payload = {"event": "log", "logger": record.name, "message": record.getMessage()[:200]}
        line = {
            "ts": datetime.fromtimestamp(record.created, UTC).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
            "level": record.levelname,
            **payload,
        }
        return json.dumps(line, ensure_ascii=False, separators=(",", ":"))


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonEventFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level.upper() if level.upper() in _LEVELS else "INFO")
    # The request middleware emits request_received/request_completed; the
    # uvicorn access log would duplicate them with client addresses and raw
    # query strings, so it is silenced. SDK/HTTP client debug logs could carry
    # request bodies, so they are capped at WARNING.
    for noisy in ("uvicorn.access", "httpx", "httpx2", "httpcore", "anthropic"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").disabled = True
