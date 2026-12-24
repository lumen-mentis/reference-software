"""Chat use case: context from own recent successful chats -> AI -> commit."""

from __future__ import annotations

from app.bootstrap.logging import log_event
from app.domain.errors import AppError, DatabaseError, ErrorCode
from app.domain.records import ChatRecord
from app.repositories.sqlite_repository import SQLiteRepository
from app.services.ai_gateway import AIGateway
from chatbot_core import build_context

CONTEXT_PAIRS = 5  # v0.1.1: fixed maximum of five successful Q/A pairs


class ChatService:
    def __init__(self, repository: SQLiteRepository, gateway: AIGateway) -> None:
        self._repo = repository
        self._gateway = gateway

    def ask(self, user_id: int, question: str, request_id: str) -> ChatRecord:
        try:
            history = self._repo.get_recent_chats(user_id, CONTEXT_PAIRS)
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        messages = build_context(history, question, max_pairs=CONTEXT_PAIRS)
        answer = self._gateway.generate_ai_response(messages, request_id, user_id)
        try:
            record = self._repo.save_chat(user_id, question, answer, request_id)
        except DatabaseError:
            log_event("db_save_failed", level="ERROR", request_id=request_id,
                      user_id=user_id, error_code=ErrorCode.DB_ERROR.value)
            raise AppError(ErrorCode.DB_ERROR) from None
        log_event("db_save_success", request_id=request_id, user_id=user_id, chat_id=record.id)
        return record
