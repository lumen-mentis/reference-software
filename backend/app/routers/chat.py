"""API-05: POST /api/chat."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.domain.records import UserRecord
from app.routers.deps import current_user
from app.schemas.dto import ChatRequest, public_chat, success

router = APIRouter(prefix="/api")


@router.post("/chat")
def send_question(
    request: Request,
    user: Annotated[UserRecord, Depends(current_user)],
    body: ChatRequest,
) -> JSONResponse:
    record = request.app.state.services.chat.ask(user.id, body.question, request.state.request_id)
    return JSONResponse(success(public_chat(record)), status_code=200)
