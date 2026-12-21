
"""add resources notes to partnership

Revision ID: 10690206e564
Revises: 115ba570f6f5
Create Date: 2026-12-21 05:31:29.607897

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '10690206e564'
down_revision: Union[str, None] = '115ba570f6f5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "partnerships",
        sa.Column("resources_notes", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("partnerships", "resources_notes")
