"""Database session management using SQLAlchemy 2."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from api.core.config import settings
from api.db.base import Base

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables defined on the Base metadata.

    In Phase 2, no domain models are registered, so this creates no tables.
    This exists to validate the database connection and Alembic baseline.
    """
    Base.metadata.create_all(bind=engine)
