import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

class PartnershipContact(Base):
    __tablename__ = "partnership_contacts"

    __table_args__ = (
        CheckConstraint(
            "contact_type IN ('PRIMARY', 'SECONDARY')",
            name="ck_partnership_contacts_contact_type",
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

    contact_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    honorific: Mapped[str | None] = mapped_column(String(30))
    position: Mapped[str | None] = mapped_column(String(150))
    phone_number: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(255))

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
        back_populates="contacts",
        lazy="raise",
    )

Index(
    "uq_partnership_contacts_type",
    PartnershipContact.partnership_id,
    PartnershipContact.contact_type,
    unique=True,
)

Index(
    "ix_partnership_contacts_email",
    PartnershipContact.email,
)
