import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

class Partnership(Base):
    __tablename__ = "partnerships"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    partner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partners.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )

    partner = relationship(
        "Partner",
        lazy="raise",
    )

    partner_type_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partner_types.id", ondelete="RESTRICT"),
        nullable=False,
    )

    company_brand: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    company_legal_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    city: Mapped[str | None] = mapped_column(String(150))
    country: Mapped[str | None] = mapped_column(String(150))
    website: Mapped[str | None] = mapped_column(String(500))
    folder_link: Mapped[str | None] = mapped_column(String(1000))

    register_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    business_description: Mapped[str | None] = mapped_column(Text)
    core_solution_category: Mapped[str | None] = mapped_column(String(150))
    partner_label: Mapped[str | None] = mapped_column(String(150))
    product: Mapped[str | None] = mapped_column(Text)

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
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    partner_type = relationship(
        "PartnerType",
        lazy="raise",
    )
    created_by_user = relationship(
        "User",
        foreign_keys=[created_by],
        lazy="raise",
    )
    updated_by_user = relationship(
        "User",
        foreign_keys=[updated_by],
        lazy="raise",
    )

    contacts = relationship(
        "PartnershipContact",
        back_populates="partnership",
        cascade="all, delete-orphan",
        order_by="PartnershipContact.contact_type",
        lazy="raise",
    )

    contract_periods = relationship(
        "PartnershipContractPeriod",
        back_populates="partnership",
        cascade="all, delete-orphan",
        order_by="PartnershipContractPeriod.start_date",
        lazy="raise",
    )

    agreements = relationship(
        "PartnershipAgreement",
        back_populates="partnership",
        cascade="all, delete-orphan",
        order_by="PartnershipAgreement.agreement_type",
        lazy="raise",
    )

    documents = relationship(
        "PartnershipDocument",
        back_populates="partnership",
        cascade="all, delete-orphan",
        order_by="PartnershipDocument.uploaded_at.desc()",
        lazy="raise",
    )

    initiatives = relationship(
        "PartnershipInitiative",
        back_populates="partnership",
        cascade="all, delete-orphan",
        lazy="raise",
    )

Index(
    "ix_partnerships_partner_type_id",
    Partnership.partner_type_id,
)

Index(
    "ix_partnerships_register_status",
    Partnership.register_status,
)

Index(
    "uq_partnerships_company_legal_name_live_lower",
    func.lower(Partnership.company_legal_name),
    unique=True,
    postgresql_where=Partnership.deleted_at.is_(None),
)
