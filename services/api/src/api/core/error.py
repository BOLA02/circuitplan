"""Structured API error responses."""

from fastapi import HTTPException


def http_error(status_code: int, code: str, message: str) -> HTTPException:
    """Create a structured HTTPException with a dict detail body."""
    return HTTPException(
        status_code=status_code,
        detail={
            "error": code,
            "details": [{"code": code, "message": message}],
        },
    )
