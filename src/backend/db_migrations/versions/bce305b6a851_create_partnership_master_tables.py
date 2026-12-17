
"""create partnership master tables

Revision ID: bce305b6a851
Revises: portfolio_0002_projects
Create Date: 2026-12-15
"""
import uuid

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "bce305b6a851"
down_revision: Union[str, None] = "portfolio_0002_projects"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

PARTNER_CATEGORIES = [
    ("PRODUCT_PARTNER", "Product Partner", "Product and technology collaboration", 1),
    ("CHANNEL_PARTNER", "Channel Partner", "Distribution and channel collaboration", 2),
    ("SERVICE_PARTNER", "Service Partner", "Professional and implementation services", 3),
    ("MARKETING_PARTNER", "Marketing Partner", "Education, talent, and community collaboration", 4),
]

PARTNER_TYPES = [
    ("TECHNOLOGY_PARTNER", "Technology Partner", "PRODUCT_PARTNER", 1),
    ("RND_PARTNER", "R&D Partner", "PRODUCT_PARTNER", 2),
    ("REFERRAL_PARTNER", "Referral Partner", "CHANNEL_PARTNER", 1),
    ("RESELLER_PARTNER", "Reseller Partner", "CHANNEL_PARTNER", 2),
    ("TECHNOLOGY_DISTRIBUTOR", "Technology Distributor", "CHANNEL_PARTNER", 3),
    ("IMPLEMENTATION_PARTNER", "Implementation Partner", "SERVICE_PARTNER", 1),
    ("SOLUTION_PARTNER", "Solution Partner", "SERVICE_PARTNER", 2),
    ("CONSULTING_PARTNER", "Consulting Partner", "SERVICE_PARTNER", 3),
    ("EDUCATION_TALENT_PARTNER", "Education and Talent Partner", "MARKETING_PARTNER", 1),
    ("COMMUNITY_INDUSTRY_ASSOCIATION_PARTNER", "Community / Industry Association Partner", "MARKETING_PARTNER", 2),
]

def upgrade() -> None:
    op.create_table(
        "partner_categories",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("partner_category_code", sa.String(50), nullable=False, unique=True),
        sa.Column("partner_category_name", sa.String(150), nullable=False),
        sa.Column("partner_category_description", sa.Text(), nullable=True),
        sa.Column("sort_order", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    op.create_index(
        "uq_partner_categories_name_lower",
        "partner_categories",
        [sa.text("lower(partner_category_name)")],
        unique=True,
    )

    op.create_table(
        "partner_types",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "partner_category_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("partner_categories.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("partner_type_code", sa.String(50), nullable=False, unique=True),
        sa.Column("partner_type_name", sa.String(150), nullable=False),
        sa.Column("partner_type_description", sa.Text(), nullable=True),
        sa.Column("sort_order", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    op.create_index(
        "uq_partner_types_name_lower",
        "partner_types",
        [sa.text("lower(partner_type_name)")],
        unique=True,
    )
    op.create_index(
        "ix_partner_types_partner_category_id",
        "partner_types",
        ["partner_category_id"],
    )

    category_ids = {
        code: uuid.uuid4()
        for code, _, _, _ in PARTNER_CATEGORIES
    }

    category_table = sa.table(
        "partner_categories",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("partner_category_code", sa.String()),
        sa.column("partner_category_name", sa.String()),
        sa.column("partner_category_description", sa.Text()),
        sa.column("sort_order", sa.SmallInteger()),
        sa.column("is_active", sa.Boolean()),
    )

    op.bulk_insert(
        category_table,
        [
            {
                "id": category_ids[code],
                "partner_category_code": code,
                "partner_category_name": name,
                "partner_category_description": description,
                "sort_order": sort_order,
                "is_active": True,
            }
            for code, name, description, sort_order in PARTNER_CATEGORIES
        ],
    )

    type_table = sa.table(
        "partner_types",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("partner_category_id", postgresql.UUID(as_uuid=True)),
        sa.column("partner_type_code", sa.String()),
        sa.column("partner_type_name", sa.String()),
        sa.column("partner_type_description", sa.Text()),
        sa.column("sort_order", sa.SmallInteger()),
        sa.column("is_active", sa.Boolean()),
    )

    op.bulk_insert(
        type_table,
        [
            {
                "id": uuid.uuid4(),
                "partner_category_id": category_ids[category_code],
                "partner_type_code": code,
                "partner_type_name": name,
                "partner_type_description": None,
                "sort_order": sort_order,
                "is_active": True,
            }
            for code, name, category_code, sort_order in PARTNER_TYPES
        ],
    )

def downgrade() -> None:
    op.drop_index("ix_partner_types_partner_category_id", table_name="partner_types")
    op.drop_index("uq_partner_types_name_lower", table_name="partner_types")
    op.drop_table("partner_types")

    op.drop_index("uq_partner_categories_name_lower", table_name="partner_categories")
    op.drop_table("partner_categories")
