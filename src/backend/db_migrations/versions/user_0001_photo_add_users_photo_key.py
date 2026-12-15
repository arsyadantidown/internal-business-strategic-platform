"""add users.photo_key (foto profil)

Revision ID: user_0001_photo
Revises: portfolio_0002_projects
Create Date: 2026-12-15

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "user_0001_photo"
down_revision: Union[str, None] = "portfolio_0002_projects"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("photo_key", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "photo_key")
