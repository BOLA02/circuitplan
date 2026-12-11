"""API dependencies."""

from typing import Annotated

from fastapi import Depends

from api.db.session import get_db
from sqlalchemy.orm import Session


DbSession = Annotated[Session, Depends(get_db)]