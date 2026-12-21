
"""remove unique constraint from partnership partner id

Revision ID: 115ba570f6f5
Revises: e521db6152ca
Create Date: 2026-12-21 04:33:31.172361

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '115ba570f6f5'
down_revision: Union[str, None] = 'e521db6152ca'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_partnerships_partner_id",
        "partnerships",
        type_="unique",
    )

def downgrade() -> None:
    op.create_unique_constraint(
        "uq_partnerships_partner_id",
        "partnerships",
        ["partner_id"],
    )