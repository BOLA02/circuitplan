"""Readiness endpoint — dependency readiness including PostgreSQL."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from api.api.deps import DbSession
from api.core.error import http_error

router = APIRouter()


@router.get("/ready", response_model=dict)
def ready(db: DbSession) -> dict:
    """Return dependency readiness.

    Checks that PostgreSQL is reachable by executing a simple query.
    """
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        raise http_error(
            status_code=503,
            code="database_unavailable",
            message="PostgreSQL is not reachable",
        ) from exc

    return {
        "status": "ready",
        "dependencies": {
            "postgresql": "reachable",
        },
    }