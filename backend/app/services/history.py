"""Owned chat history with cursor pagination (limit + 1 lookahead)."""

from __future__ import annotations

from app.domain.errors import AppError, DatabaseError, ErrorCode
from app.domain.records import ChatRecord
from app.repositories.sqlite_repository import SQLiteRepository


class HistoryService:
    def __init__(self, repository: SQLiteRepository) -> None:
        self._repo = repository

    def list_chats(
        self, user_id: int, limit: int, before_id: int | None
    ) -> tuple[list[ChatRecord], int | None]:
        try:
            rows = self._repo.get_user_chats(user_id, limit + 1, before_id)
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        items = rows[:limit]
        next_cursor = items[-1].id if len(rows) > limit and items else None
        return items, next_cursor
