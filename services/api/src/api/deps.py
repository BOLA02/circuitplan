"""API dependencies."""

from fastapi import Depends

from api.db.session import get_db
from sqlalchemy.orm import Session


def get_db_session() -> Session:
    """Dependency that provides a database session."""
    return Depends(get_db)