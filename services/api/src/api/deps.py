"""API dependencies."""

from fastapi import Depends
from sqlalchemy.orm import Session

from api.db.session import get_db


def get_db_session() -> Session:
    """Dependency that provides a database session."""
    return Depends(get_db)
