"""FastAPI application entry point."""

from fastapi import FastAPI

from api.api.router import api_router
from api.core.config import settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
    )

    app.include_router(api_router)

    return app


app = create_app()
