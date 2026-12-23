
"""add agreement file metadata

Revision ID: 07ef99888440
Revises: 021843b22cdf
Create Date: 2026-12-16 07:59:25.966892
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "07ef99888440"
down_revision: Union[str, None] = "021843b22cdf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "partnership_agreements",
        sa.Column("file_key", sa.String(length=1000), nullable=True),
    )
    op.add_column(
        "partnership_agreements",
        sa.Column("file_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "partnership_agreements",
        sa.Column("mime_type", sa.String(length=150), nullable=True),
    )
    op.add_column(
        "partnership_agreements",
        sa.Column("file_size", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("partnership_agreements", "file_size")
    op.drop_column("partnership_agreements", "mime_type")
    op.drop_column("partnership_agreements", "file_name")
    op.drop_column("partnership_agreements", "file_key")
