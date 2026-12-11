"""SQLAlchemy 2 declarative base."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models.

    No engineering domain models are defined in Phase 2.
    This baseline exists to establish Alembic migration support.
    """
    pass