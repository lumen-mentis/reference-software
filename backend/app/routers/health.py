"""API-07: GET /api/health (liveness only; not a DB/AI readiness check)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.schemas.dto import success

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> JSONResponse:
    return JSONResponse(success({"status": "ok"}), status_code=200)
