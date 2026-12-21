import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class TransitFareRule(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "transit_fare_rules"

    origin_zone_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.transit_zones.id", ondelete="RESTRICT"),
        nullable=False,
    )

    destination_zone_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.transit_zones.id", ondelete="RESTRICT"),
        nullable=False,
    )

    transport_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey("app.currencies.code", ondelete="RESTRICT"),
        nullable=False,
    )

    base_fare: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    per_km_rate: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 4),
        nullable=True,
    )

    surcharge: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        server_default=text("0"),
    )

    source_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.data_sources.id", ondelete="RESTRICT"),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'draft'"),
    )

    verified_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    effective_from: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    effective_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "origin_zone_id <> destination_zone_id",
            name="fare_rule_distinct_zones",
        ),
        CheckConstraint(
            "length(trim(transport_mode)) > 0",
            name="fare_rule_transport_mode_not_empty",
        ),
        CheckConstraint(
            "base_fare >= 0",
            name="fare_rule_base_fare_non_negative",
        ),
        CheckConstraint(
            "per_km_rate IS NULL OR per_km_rate >= 0",
            name="fare_rule_per_km_rate_non_negative",
        ),
        CheckConstraint(
            "surcharge >= 0",
            name="fare_rule_surcharge_non_negative",
        ),
        CheckConstraint(
            """
            status IN (
                'draft',
                'unverified',
                'verified',
                'retired'
            )
            """,
            name="fare_rule_valid_status",
        ),
        CheckConstraint(
            """
            status <> 'verified'
            OR (
                source_id IS NOT NULL
                AND verified_by_user_id IS NOT NULL
                AND verified_at IS NOT NULL
            )
            """,
            name="fare_rule_verified_requires_evidence",
        ),
        CheckConstraint(
            """
            effective_until IS NULL
            OR effective_until > effective_from
            """,
            name="fare_rule_valid_effective_period",
        ),
        Index(
            "ix_fare_rules_route_mode_status",
            "origin_zone_id",
            "destination_zone_id",
            "transport_mode",
            "status",
        ),
        Index(
            "ix_fare_rules_destination",
            "destination_zone_id",
        ),
        Index(
            "ix_fare_rules_effective_from",
            "effective_from",
        ),
    )