"""Baseline revision

Revision ID: 0001_baseline
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_baseline"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Baseline migration — no tables created in Phase 2.

    Establishes the Alembic version table so future domain model
    migrations can build on this foundation.
    """
    pass


def downgrade() -> None:
    """No-op downgrade for baseline."""
    pass