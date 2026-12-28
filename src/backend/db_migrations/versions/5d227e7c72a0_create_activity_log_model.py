
"""create activity_log_model

Revision ID: 5d227e7c72a0
Revises: 10690206e564
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "5d227e7c72a0"
down_revision: Union[str, None] = "10690206e564"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table(
        "activity_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action", sa.String(length=20), nullable=False),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_role_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("actor_role_name", sa.String(length=100), nullable=True),
        sa.Column("entity_type", sa.String(length=20), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("entity_name", sa.String(length=255), nullable=False),
        sa.Column(
            "details",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["actor_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_activity_logs_action",
        "activity_logs",
        ["action"],
        unique=False,
    )

    op.create_index(
        "ix_activity_logs_created_at",
        "activity_logs",
        [sa.text("created_at DESC")],
        unique=False,
    )

    op.create_index(
        "ix_activity_logs_entity_type",
        "activity_logs",
        ["entity_type"],
        unique=False,
    )

def downgrade() -> None:
    op.drop_index(
        "ix_activity_logs_entity_type",
        table_name="activity_logs",
    )
    op.drop_index(
        "ix_activity_logs_created_at",
        table_name="activity_logs",
    )
    op.drop_index(
        "ix_activity_logs_action",
        table_name="activity_logs",
    )
    op.drop_table("activity_logs")
