"""Contract error codes (common/errors.md) and the application exception."""

from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    BAD_REQUEST = "BAD_REQUEST"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    USERNAME_EXISTS = "USERNAME_EXISTS"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    DB_ERROR = "DB_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    AI_API_ERROR = "AI_API_ERROR"
    AI_RATE_LIMIT = "AI_RATE_LIMIT"
    AI_TIMEOUT = "AI_TIMEOUT"


HTTP_STATUS: dict[ErrorCode, int] = {
    ErrorCode.BAD_REQUEST: 400,
    ErrorCode.INVALID_CREDENTIALS: 401,
    ErrorCode.UNAUTHORIZED: 401,
    ErrorCode.FORBIDDEN: 403,
    ErrorCode.USERNAME_EXISTS: 409,
    ErrorCode.VALIDATION_ERROR: 422,
    ErrorCode.DB_ERROR: 500,
    ErrorCode.INTERNAL_ERROR: 500,
    ErrorCode.AI_API_ERROR: 502,
    ErrorCode.AI_RATE_LIMIT: 503,
    ErrorCode.AI_TIMEOUT: 504,
}

# User-facing messages. Never include upstream/provider or internal details.
MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.BAD_REQUEST: "잘못된 요청입니다.",
    ErrorCode.INVALID_CREDENTIALS: "아이디 또는 비밀번호가 올바르지 않습니다.",
    ErrorCode.UNAUTHORIZED: "로그인이 필요합니다.",
    ErrorCode.FORBIDDEN: "허용되지 않은 요청입니다.",
    ErrorCode.USERNAME_EXISTS: "이미 사용 중인 아이디입니다.",
    ErrorCode.VALIDATION_ERROR: "입력값이 올바르지 않습니다.",
    ErrorCode.DB_ERROR: "데이터 처리 중 오류가 발생했습니다.",
    ErrorCode.INTERNAL_ERROR: "서버 내부 오류가 발생했습니다.",
    ErrorCode.AI_API_ERROR: "AI 응답을 가져오지 못했습니다.",
    ErrorCode.AI_RATE_LIMIT: "AI 사용량 제한으로 잠시 후 다시 시도해 주세요.",
    ErrorCode.AI_TIMEOUT: "AI 응답 시간이 초과되었습니다.",
}


class AppError(Exception):
    """An error that maps directly to a contract error response."""

    def __init__(self, code: ErrorCode, message: str | None = None) -> None:
        self.code = code
        self.status_code = HTTP_STATUS[code]
        self.message = message or MESSAGES[code]
        super().__init__(code.value)


class DatabaseError(Exception):
    """Repository failure (connection, SQL, constraint or commit)."""


class DuplicateUsernameError(DatabaseError):
    """UNIQUE(username) violation."""
