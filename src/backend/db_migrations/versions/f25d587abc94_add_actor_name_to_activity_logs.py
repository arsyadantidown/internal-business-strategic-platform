"""add actor_name to activity_logs

Revision ID: f25d587abc94
Revises: 5d227e7c72a0
Create Date: 2026-12-28 07:52:42.198760

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'f25d587abc94'
down_revision: Union[str, None] = '5d227e7c72a0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
        "activity_logs",
        sa.Column("actor_name", sa.String(length=150), nullable=True),
    )

    op.execute(
        """
        UPDATE activity_logs
        SET actor_name = users.full_name
        FROM users
        WHERE activity_logs.actor_id = users.id
        """
    )

    op.alter_column(
        "activity_logs",
        "actor_name",
        existing_type=sa.String(length=150),
        nullable=False,
    )

def downgrade() -> None:
    op.drop_column("activity_logs", "actor_name")
