import uuid
from datetime import datetime

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class EmergencyContact(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "emergency_contacts"

    country_code: Mapped[str] = mapped_column(
        CHAR(2),
        ForeignKey("app.countries.code", ondelete="RESTRICT"),
        nullable=False,
    )

    service_type: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    organization_name: Mapped[str | None] = mapped_column(
        String(160),
        nullable=True,
    )

    phone_e164: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    alternative_phone: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    source_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.data_sources.id", ondelete="RESTRICT"),
        nullable=True,
    )

    verified_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    review_due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft",
        server_default="draft",
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'unverified', 'verified', 'retired')",
            name="valid_emergency_contact_status",
        ),
        CheckConstraint(
            """
            status != 'verified'
            OR (
                source_id IS NOT NULL
                AND verified_by_user_id IS NOT NULL
                AND verified_at IS NOT NULL
            )
            """,
            name="verified_emergency_contact_requirements",
        ),
        CheckConstraint(
            """
            review_due_at IS NULL
            OR verified_at IS NULL
            OR review_due_at >= verified_at
            """,
            name="emergency_contact_review_date_order",
        ),
        Index(
            "ix_emergency_contacts_country_status_service",
            "country_code",
            "status",
            "service_type",
        ),
    )