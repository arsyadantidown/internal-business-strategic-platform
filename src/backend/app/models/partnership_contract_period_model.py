import uuid
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

class PartnershipContractPeriod(Base):
    __tablename__ = "partnership_contract_periods"

    __table_args__ = (
        CheckConstraint(
            "end_date > start_date",
            name="ck_partnership_contract_periods_end_after_start",
        ),
        CheckConstraint(
            "contract_type IN ('NEW', 'RENEWAL')",
            name="ck_partnership_contract_periods_contract_type",
        ),
        CheckConstraint(
            "exclusivity_status IN ('NON_EXCLUSIVE', 'PROJECT_BASED_EXCLUSIVITY')",
            name="ck_partnership_contract_periods_exclusivity_status",
        ),
        CheckConstraint(
            "(contract_type = 'NEW' AND previous_period_id IS NULL) OR "
            "(contract_type = 'RENEWAL' AND previous_period_id IS NOT NULL)",
            name="ck_partnership_contract_periods_previous_period",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    partnership_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partnerships.id", ondelete="RESTRICT"),
        nullable=False,
    )
    previous_period_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partnership_contract_periods.id", ondelete="RESTRICT"),
    )

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    contract_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    exclusivity_status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    partnership = relationship(
        "Partnership",
        back_populates="contract_periods",
        lazy="raise",
    )
    previous_period = relationship(
        "PartnershipContractPeriod",
        remote_side="PartnershipContractPeriod.id",
        foreign_keys=[previous_period_id],
        lazy="raise",
    )

Index(
    "ix_partnership_contract_periods_partnership_id",
    PartnershipContractPeriod.partnership_id,
)

Index(
    "ix_partnership_contract_periods_previous_period_id",
    PartnershipContractPeriod.previous_period_id,
)
