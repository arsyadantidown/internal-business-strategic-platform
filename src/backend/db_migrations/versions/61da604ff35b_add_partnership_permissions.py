"""add partnership permissions

Revision ID: 61da604ff35b
Revises: 8613267bb0c5
Create Date: 2026-12-15 06:51:04.350689
"""

from alembic import op
import sqlalchemy as sa
import uuid

revision = "61da604ff35b"
down_revision = "8613267bb0c5"
branch_labels = None
depends_on = None

def upgrade() -> None:
    permissions = sa.table(
        "permissions",
        sa.column("id", sa.Uuid()),
        sa.column("code", sa.String),
        sa.column("name", sa.String),
        sa.column("description", sa.Text),
    )

    op.bulk_insert(
        permissions,
        [
            {
                "id": uuid.uuid4(),
                "code": "partnership.view",
                "name": "View Partnership",
                "description": "Melihat daftar dan detail partnership.",
            },
            {
                "id": uuid.uuid4(),
                "code": "partnership.manage",
                "name": "Manage Partnership",
                "description": "Membuat, memperbarui, dan menghapus partnership.",
            },
        ],
    )

def downgrade() -> None:
    op.execute(
        sa.text(
            """
            DELETE FROM permissions
            WHERE code IN (
                'partnership.view',
                'partnership.manage'
            )
            """
        )
    )
