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

class PartnershipInitiative(Base):
    __tablename__ = "partnership_initiatives"
    
    __table_args__ = (
    CheckConstraint(
        "contract_lead IN ('PARTNER', 'BANGUNINDO')",
        name="ck_partnership_initiatives_contract_lead",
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
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="RESTRICT"),
    )
    product_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="RESTRICT"),
    )
    end_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="RESTRICT"),
    )

    contract_lead: Mapped[str] = mapped_column(
        String(20),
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
        back_populates="initiatives",
        lazy="raise",
    )
    project = relationship(
        "Project",
        lazy="raise",
    )
    product = relationship(
        "Product",
        lazy="raise",
    )
    end_user = relationship(
        "Customer",
        lazy="raise",
    )

Index(
    "ix_partnership_initiatives_partnership_id",
    PartnershipInitiative.partnership_id,
)

Index(
    "ix_partnership_initiatives_project_id",
    PartnershipInitiative.project_id,
)

Index(
    "ix_partnership_initiatives_product_id",
    PartnershipInitiative.product_id,
)

Index(
    "ix_partnership_initiatives_end_user_id",
    PartnershipInitiative.end_user_id,
)
