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

class PartnershipAgreement(Base):
    __tablename__ = "partnership_agreements"

    __table_args__ = (
        CheckConstraint(
            "agreement_type IN ('NDA', 'PKS')",
            name="ck_partnership_agreements_type",
        ),
        CheckConstraint(
            "status IN ('NOT_STARTED', 'ACTIVE', 'EXPIRED', 'TERMINATED')",
            name="ck_partnership_agreements_status",
        ),
        CheckConstraint(
            "end_date IS NULL OR end_date > start_date",
            name="ck_partnership_agreements_end_after_start",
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
    previous_agreement_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partnership_agreements.id", ondelete="RESTRICT"),
    )

    agreement_type: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    file_url: Mapped[str | None] = mapped_column(String(1000))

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
        back_populates="agreements",
        lazy="raise",
    )
    previous_agreement = relationship(
        "PartnershipAgreement",
        remote_side="PartnershipAgreement.id",
        foreign_keys=[previous_agreement_id],
        lazy="raise",
    )

Index(
    "ix_partnership_agreements_partnership_type",
    PartnershipAgreement.partnership_id,
    PartnershipAgreement.agreement_type,
)

Index(
    "ix_partnership_agreements_previous_agreement_id",
    PartnershipAgreement.previous_agreement_id,
)
