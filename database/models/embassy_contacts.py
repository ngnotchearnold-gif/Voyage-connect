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
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class EmbassyContact(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "embassy_contacts"

    mission_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.embassy_missions.id", ondelete="RESTRICT"),
        nullable=False,
    )

    contact_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    contact_value: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
    )

    source_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.data_sources.id", ondelete="RESTRICT"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="draft",
    )

    __table_args__ = (
        CheckConstraint(
            "contact_type IN ('phone', 'email', 'emergency')",
            name="embassy_contact_valid_type",
        ),
        CheckConstraint(
            "length(trim(contact_value)) > 0",
            name="embassy_contact_value_not_empty",
        ),
        CheckConstraint(
            "status IN ('draft', 'unverified', 'verified', 'retired')",
            name="embassy_contact_valid_status",
        ),
        CheckConstraint(
            """
            status != 'verified'
            OR (
                source_id IS NOT NULL
                AND verified_at IS NOT NULL
            )
            """,
            name="embassy_contact_verified_requirements",
        ),
        Index(
            "ix_embassy_contacts_mission",
            "mission_id",
        ),
    )