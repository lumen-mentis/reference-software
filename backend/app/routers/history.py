"""API-06: GET /api/me/chats (ChatHistoryQuery: limit 1..100 default 20, before_id >= 1)."""

from __future__ import annotations

import re
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.domain.errors import AppError, ErrorCode
from app.domain.records import UserRecord
from app.routers.deps import current_user
from app.schemas.dto import public_chat, success

router = APIRouter(prefix="/api/me")
_INT = re.compile(r"[0-9]{1,18}")
_ALLOWED_PARAMS = {"limit", "before_id"}


def _parse_query(request: Request) -> tuple[int, int | None]:
    params = request.query_params
    keys = [k for k, _ in params.multi_items()]
    if set(keys) - _ALLOWED_PARAMS or len(keys) != len(set(keys)):
        raise AppError(ErrorCode.VALIDATION_ERROR)
    limit = 20
    if "limit" in params:
        raw = params["limit"]
        if not _INT.fullmatch(raw) or not 1 <= int(raw) <= 100:
            raise AppError(ErrorCode.VALIDATION_ERROR, "입력값이 올바르지 않습니다: limit")
        limit = int(raw)
    before_id = None
    if "before_id" in params:
        raw = params["before_id"]
        if not _INT.fullmatch(raw) or int(raw) < 1:
            raise AppError(ErrorCode.VALIDATION_ERROR, "입력값이 올바르지 않습니다: before_id")
        before_id = int(raw)
    return limit, before_id


@router.get("/chats")
def list_chats(
    request: Request, user: Annotated[UserRecord, Depends(current_user)]
) -> JSONResponse:
    limit, before_id = _parse_query(request)
    items, next_cursor = request.app.state.services.history.list_chats(user.id, limit, before_id)
    data = {"items": [public_chat(c) for c in items], "next_cursor": next_cursor}
    return JSONResponse(success(data), status_code=200)
