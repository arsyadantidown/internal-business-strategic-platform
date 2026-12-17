
"""update partnership document structure

Revision ID: e521db6152ca
Revises: 07ef99888440
Create Date: 2026-12-17 08:08:13.182492

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e521db6152ca"
down_revision: Union[str, None] = "07ef99888440"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Remove old partnership agreements table.
    op.drop_index(
        "ix_partnership_agreements_partnership_type",
        table_name="partnership_agreements",
    )
    op.drop_index(
        "ix_partnership_agreements_previous_agreement_id",
        table_name="partnership_agreements",
    )
    op.drop_table("partnership_agreements")

    # Remove previous-period relationship.
    op.drop_index(
        "ix_partnership_contract_periods_previous_period_id",
        table_name="partnership_contract_periods",
    )
    op.drop_constraint(
        "partnership_contract_periods_previous_period_id_fkey",
        "partnership_contract_periods",
        type_="foreignkey",
    )
    op.drop_constraint(
        "ck_partnership_contract_periods_previous_period",
        "partnership_contract_periods",
        type_="check",
    )
    op.drop_column(
        "partnership_contract_periods",
        "previous_period_id",
    )

    # Update exclusivity constraint.
    op.drop_constraint(
        "ck_partnership_contract_periods_exclusivity_status",
        "partnership_contract_periods",
        type_="check",
    )
    op.create_check_constraint(
        "ck_partnership_contract_periods_exclusivity_status",
        "partnership_contract_periods",
        """
        exclusivity_status IN (
            'EXCLUSIVE',
            'NON_EXCLUSIVE',
            'PROJECT_BASED_EXCLUSIVITY'
        )
        """,
    )

    # Update partnership documents.
    op.add_column(
        "partnership_documents",
        sa.Column("document_type", sa.String(length=10), nullable=False),
    )
    op.add_column(
        "partnership_documents",
        sa.Column("file_key", sa.String(length=1000), nullable=True),
    )

    op.alter_column(
        "partnership_documents",
        "file_name",
        existing_type=sa.VARCHAR(length=255),
        nullable=True,
    )
    op.alter_column(
        "partnership_documents",
        "file_url",
        existing_type=sa.VARCHAR(length=1000),
        nullable=True,
    )

    op.create_check_constraint(
        "ck_partnership_documents_type",
        "partnership_documents",
        "document_type IN ('NDA', 'PKS')",
    )


def downgrade() -> None:
    # Restore partnership documents structure.
    op.drop_constraint(
        "ck_partnership_documents_type",
        "partnership_documents",
        type_="check",
    )

    op.alter_column(
        "partnership_documents",
        "file_url",
        existing_type=sa.VARCHAR(length=1000),
        nullable=False,
    )
    op.alter_column(
        "partnership_documents",
        "file_name",
        existing_type=sa.VARCHAR(length=255),
        nullable=False,
    )

    op.drop_column("partnership_documents", "file_key")
    op.drop_column("partnership_documents", "document_type")

    # Restore exclusivity constraint.
    op.drop_constraint(
        "ck_partnership_contract_periods_exclusivity_status",
        "partnership_contract_periods",
        type_="check",
    )
    op.create_check_constraint(
        "ck_partnership_contract_periods_exclusivity_status",
        "partnership_contract_periods",
        """
        exclusivity_status IN (
            'NON_EXCLUSIVE',
            'PROJECT_BASED_EXCLUSIVITY'
        )
        """,
    )

    # Restore previous-period relationship.
    op.add_column(
        "partnership_contract_periods",
        sa.Column("previous_period_id", sa.UUID(), nullable=True),
    )
    op.create_foreign_key(
        "partnership_contract_periods_previous_period_id_fkey",
        "partnership_contract_periods",
        "partnership_contract_periods",
        ["previous_period_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_index(
        "ix_partnership_contract_periods_previous_period_id",
        "partnership_contract_periods",
        ["previous_period_id"],
        unique=False,
    )
    op.create_check_constraint(
        "ck_partnership_contract_periods_previous_period",
        "partnership_contract_periods",
        """
        (contract_type = 'NEW' AND previous_period_id IS NULL)
        OR
        (contract_type = 'RENEWAL' AND previous_period_id IS NOT NULL)
        """,
    )

    # Restore old partnership agreements table.
    op.create_table(
        "partnership_agreements",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("partnership_id", sa.UUID(), nullable=False),
        sa.Column("previous_agreement_id", sa.UUID(), nullable=True),
        sa.Column("agreement_type", sa.VARCHAR(length=10), nullable=False),
        sa.Column("status", sa.VARCHAR(length=20), nullable=False),
        sa.Column("start_date", sa.DATE(), nullable=True),
        sa.Column("end_date", sa.DATE(), nullable=True),
        sa.Column("file_url", sa.VARCHAR(length=1000), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("file_key", sa.VARCHAR(length=1000), nullable=True),
        sa.Column("file_name", sa.VARCHAR(length=255), nullable=True),
        sa.Column("mime_type", sa.VARCHAR(length=150), nullable=True),
        sa.Column("file_size", sa.INTEGER(), nullable=True),
        sa.CheckConstraint(
            "agreement_type IN ('NDA', 'PKS')",
            name="ck_partnership_agreements_type",
        ),
        sa.CheckConstraint(
            """
            status IN (
                'NOT_STARTED',
                'ACTIVE',
                'EXPIRED',
                'TERMINATED'
            )
            """,
            name="ck_partnership_agreements_status",
        ),
        sa.CheckConstraint(
            "end_date IS NULL OR end_date > start_date",
            name="ck_partnership_agreements_end_after_start",
        ),
        sa.ForeignKeyConstraint(
            ["partnership_id"],
            ["partnerships.id"],
            name="partnership_agreements_partnership_id_fkey",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["previous_agreement_id"],
            ["partnership_agreements.id"],
            name="partnership_agreements_previous_agreement_id_fkey",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="partnership_agreements_pkey"),
    )

    op.create_index(
        "ix_partnership_agreements_previous_agreement_id",
        "partnership_agreements",
        ["previous_agreement_id"],
        unique=False,
    )
    op.create_index(
        "ix_partnership_agreements_partnership_type",
        "partnership_agreements",
        ["partnership_id", "agreement_type"],
        unique=False,
    )
