"""Public request DTOs and response projections (v0.1.1 JSON Schemas).

Requests are strict (no type coercion) and reject unknown fields. Response
helpers map internal records to the exact public shapes; hashes, tokens and
request IDs are never included.
"""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.records import ChatRecord, UserRecord

Username = Annotated[str, Field(min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")]
# Passwords are not trimmed: whitespace is part of the password.
Password = Annotated[str, Field(min_length=8, max_length=128)]


def _is_utf8_encodable(value: str) -> bool:
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:  # lone surrogates
        return False
    return True


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class RegisterRequest(_Strict):
    username: Username
    password: Password


class LoginRequest(_Strict):
    username: Username
    password: Password


class ChatRequest(_Strict):
    question: str

    @field_validator("question")
    @classmethod
    def trim_and_check(cls, value: str) -> str:
        if "\x00" in value or not _is_utf8_encodable(value):
            raise ValueError("question contains characters that cannot be stored")
        trimmed = value.strip()
        if not 1 <= len(trimmed) <= 2000:
            raise ValueError("question must be 1 to 2000 characters after trimming")
        return trimmed


def success(data: Any) -> dict[str, Any]:
    return {"success": True, "data": data, "error": None}


def failure(code: str, message: str) -> dict[str, Any]:
    return {"success": False, "data": None, "error": {"code": code, "message": message}}


def public_user(user: UserRecord) -> dict[str, Any]:
    return {"user_id": user.id, "username": user.username}


def registered_user(user: UserRecord) -> dict[str, Any]:
    return {"user_id": user.id, "username": user.username, "created_at": user.created_at}


def public_chat(chat: ChatRecord) -> dict[str, Any]:
    return {
        "chat_id": chat.id,
        "question": chat.question,
        "answer": chat.answer,
        "created_at": chat.created_at,
    }
