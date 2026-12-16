
"""link partnerships to partners

Revision ID: 195910f7e437
Revises: 61da604ff35b
Create Date: 2026-12-15 09:27:48.679699

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '195910f7e437'
down_revision: Union[str, None] = '61da604ff35b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "partnerships",
        sa.Column("partner_id", postgresql.UUID(as_uuid=True), nullable=False),
    )

    op.create_unique_constraint(
        "uq_partnerships_partner_id",
        "partnerships",
        ["partner_id"],
    )

    op.create_foreign_key(
        "fk_partnerships_partner_id_partners",
        "partnerships",
        "partners",
        ["partner_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_partnerships_partner_id_partners",
        "partnerships",
        type_="foreignkey",
    )

    op.drop_constraint(
        "uq_partnerships_partner_id",
        "partnerships",
        type_="unique",
    )

    op.drop_column("partnerships", "partner_id")
