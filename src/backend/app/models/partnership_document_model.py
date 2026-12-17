import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PartnershipDocument(Base):
    __tablename__ = "partnership_documents"

    __table_args__ = (
        CheckConstraint(
            "document_type IN ('NDA', 'PKS')",
            name="ck_partnership_documents_type",
        ),
        CheckConstraint(
            """
            (file_url IS NOT NULL AND length(trim(file_url)) > 0)
            OR
            (file_key IS NOT NULL AND length(trim(file_key)) > 0)
            """,
            name="ck_partnership_documents_file_or_url",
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

    document_type: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )
    file_name: Mapped[str | None] = mapped_column(String(255))
    file_url: Mapped[str | None] = mapped_column(String(1000))
    file_key: Mapped[str | None] = mapped_column(String(1000))
    mime_type: Mapped[str | None] = mapped_column(String(150))
    file_size: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
    )

    partnership = relationship(
        "Partnership",
        back_populates="documents",
        lazy="raise",
    )
    uploaded_by_user = relationship(
        "User",
        foreign_keys=[uploaded_by],
        lazy="raise",
    )


Index(
    "ix_partnership_documents_partnership_id",
    PartnershipDocument.partnership_id,
)
