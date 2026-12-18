import uuid

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

class PartnerType(Base):
    __tablename__ = "partner_types"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    partner_category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("partner_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    partner_type_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )
    partner_type_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    partner_type_description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    sort_order: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    partner_category = relationship(
        "PartnerCategory",
        lazy="raise",
    )

Index(
    "uq_partner_types_name_lower",
    func.lower(PartnerType.partner_type_name),
    unique=True,
)

Index(
    "ix_partner_types_partner_category_id",
    PartnerType.partner_category_id,
)