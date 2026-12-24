"""Internal DB records (internal/repository.md). Never serialized directly."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UserRecord:
    id: int
    username: str
    password_hash: str
    created_at: str

    def __repr__(self) -> str:
        return f"UserRecord(id={self.id}, username={self.username!r})"


@dataclass(frozen=True)
class SessionRecord:
    token_hash: str
    user_id: int
    created_at: str
    expires_at: str

    def __repr__(self) -> str:
        return f"SessionRecord(user_id={self.user_id}, expires_at={self.expires_at!r})"


@dataclass(frozen=True)
class ChatRecord:
    id: int
    user_id: int
    question: str
    answer: str
    created_at: str
    request_id: str

    def __repr__(self) -> str:
        return f"ChatRecord(id={self.id}, user_id={self.user_id})"
