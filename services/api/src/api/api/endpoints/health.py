"""Health endpoint — API process health."""

from fastapi import APIRouter

from api.core.config import settings

router = APIRouter()


@router.get("/health", response_model=dict)
def health() -> dict:
    """Return API process health.

    This endpoint checks only the API process itself, not external dependencies.
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }
