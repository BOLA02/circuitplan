"""Structured API error responses."""

from fastapi import HTTPException
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """A single error detail."""

    code: str
    message: str


class ErrorResponse(BaseModel):
    """Standardized error response envelope."""

    error: str
    details: list[ErrorDetail] | None = None


def http_error(status_code: int, code: str, message: str) -> HTTPException:
    """Create a structured HTTPException."""
    return HTTPException(
        status_code=status_code,
        detail=ErrorResponse(error=code, details=[ErrorDetail(code=code, message=message)]),
    )