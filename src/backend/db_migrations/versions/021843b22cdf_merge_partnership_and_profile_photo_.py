
"""merge partnership and profile photo migrations

Revision ID: 021843b22cdf
Revises: 195910f7e437, user_0001_photo
Create Date: 2026-12-16 05:26:47.588066

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '021843b22cdf'
down_revision: Union[str, None] = ('195910f7e437', 'user_0001_photo')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
