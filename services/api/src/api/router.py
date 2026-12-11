"""API router — aggregates all endpoint routers."""

from fastapi import APIRouter

from api.api.endpoints.health import router as health_router
from api.api.endpoints.ready import router as ready_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(ready_router)
