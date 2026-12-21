import uuid
from datetime import datetime

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class EmbassyMission(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "embassy_missions"

    host_country_code: Mapped[str] = mapped_column(
        CHAR(2),
        ForeignKey("app.countries.code", ondelete="RESTRICT"),
        nullable=False,
    )

    represented_country_code: Mapped[str] = mapped_column(
        CHAR(2),
        ForeignKey("app.countries.code", ondelete="RESTRICT"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(180),
        nullable=False,
    )

    city_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.cities.id", ondelete="RESTRICT"),
        nullable=True,
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    website: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    source_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.data_sources.id", ondelete="RESTRICT"),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="draft",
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

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0",
            name="embassy_mission_name_not_empty",
        ),
        CheckConstraint(
            "status IN ('draft', 'unverified', 'verified', 'retired')",
            name="embassy_mission_valid_status",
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
            name="embassy_mission_verified_requirements",
        ),
        CheckConstraint(
            """
            review_due_at IS NULL
            OR verified_at IS NULL
            OR review_due_at >= verified_at
            """,
            name="embassy_mission_review_due_valid",
        ),
        Index(
            "ix_embassy_missions_host_country",
            "host_country_code",
        ),
        Index(
            "ix_embassy_missions_represented_country",
            "represented_country_code",
        ),
    )