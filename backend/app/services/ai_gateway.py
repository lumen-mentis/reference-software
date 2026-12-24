"""Backend internal AI contract adapter (internal/ai-context.md, logging.md).

Preserves ``generate_ai_response(messages, request_id, user_id) -> str`` and
the required ai_call_* events, delegating generation to the core engine and
mapping neutral core errors to contract error codes.
"""

from __future__ import annotations

import time
from collections.abc import Sequence

from app.bootstrap.logging import log_event
from app.domain.errors import AppError, ErrorCode
from chatbot_core import (
    AIError,
    AIRateLimitError,
    AITimeoutError,
    ChatEngine,
    validate_context,
)


class AIGateway:
    def __init__(self, engine: ChatEngine) -> None:
        self._engine = engine

    def generate_ai_response(
        self, messages: Sequence[dict[str, str]], request_id: str, user_id: int
    ) -> str:
        validate_context(messages)  # contract violation is a server bug, before any AI log
        log_event("ai_call_start", request_id=request_id, user_id=user_id)
        started = time.perf_counter()

        def elapsed() -> int:
            return int((time.perf_counter() - started) * 1000)

        try:
            answer = self._engine.generate(messages)
        except AITimeoutError:
            log_event("ai_timeout", level="WARNING", request_id=request_id,
                      error_code=ErrorCode.AI_TIMEOUT.value, latency_ms=elapsed())
            raise AppError(ErrorCode.AI_TIMEOUT) from None
        except AIRateLimitError:
            log_event("ai_call_failed", level="WARNING", request_id=request_id,
                      error_code=ErrorCode.AI_RATE_LIMIT.value, latency_ms=elapsed())
            raise AppError(ErrorCode.AI_RATE_LIMIT) from None
        except AIError:
            log_event("ai_call_failed", level="WARNING", request_id=request_id,
                      error_code=ErrorCode.AI_API_ERROR.value, latency_ms=elapsed())
            raise AppError(ErrorCode.AI_API_ERROR) from None
        except Exception as exc:  # noqa: BLE001 - logged, then surfaced as INTERNAL_ERROR
            log_event("ai_call_failed", level="ERROR", request_id=request_id,
                      error_code=ErrorCode.INTERNAL_ERROR.value, latency_ms=elapsed(),
                      exception_type=type(exc).__name__)
            raise AppError(ErrorCode.INTERNAL_ERROR) from None
        log_event("ai_call_success", request_id=request_id, latency_ms=elapsed())
        return answer
