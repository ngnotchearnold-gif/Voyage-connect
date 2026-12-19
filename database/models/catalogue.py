from datetime import datetime
import uuid
from decimal import Decimal
from sqlalchemy import (
    CHAR,
    Integer,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import (
    Base,
    UUIDPrimaryKeyMixin,
)


class EsimProvider(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Wholesale eSIM supplier."""

    __tablename__ = "esim_providers"

    code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    api_base_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class Plan(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Customer-facing eSIM package."""

    __tablename__ = "plans"

    name: Mapped[str] = mapped_column(
        String(160),
        nullable=False,
    )

    data_gb: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 3),
        nullable=True,
    )

    is_unlimited: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )

    validity_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    plan_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "validity_days > 0",
            name="validity_days_positive",
        ),
        CheckConstraint(
            "(is_unlimited = TRUE AND data_gb IS NULL) "
            "OR (is_unlimited = FALSE AND data_gb > 0)",
            name="data_gb_matches_unlimited",
        ),
    )


class ProviderPlan(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Maps a customer plan to a supplier offer."""

    __tablename__ = "provider_plans"

    provider_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.esim_providers.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.plans.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    provider_sku: Mapped[str] = mapped_column(
        String(160),
        nullable=False,
    )

    wholesale_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )

    wholesale_currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey(
            "app.currencies.code",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint(
            "provider_id",
            "provider_sku",
            name="uq_provider_plans_provider_sku",
        ),
        CheckConstraint(
            "wholesale_cost >= 0",
            name="wholesale_cost_nonnegative",
        ),
        Index(
            "ix_provider_plans_plan_status",
            "plan_id",
            "status",
        ),
    )


class PlanCoverage(Base):
    """Countries supported by a customer-facing plan."""

    __tablename__ = "plan_coverage"

    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.plans.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    country_code: Mapped[str] = mapped_column(
        CHAR(2),
        ForeignKey(
            "app.countries.code",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    coverage_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    __table_args__ = (
        Index(
            "ix_plan_coverage_country_code",
            "country_code",
        ),
    )


class PlanPrice(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Retail price by plan, currency and effective period."""

    __tablename__ = "plan_prices"

    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.plans.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey(
            "app.currencies.code",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    retail_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    ends_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "retail_amount >= 0",
            name="retail_amount_nonnegative",
        ),
        CheckConstraint(
            "ends_at IS NULL OR ends_at > starts_at",
            name="price_period_valid",
        ),
        Index(
            "ix_plan_prices_plan_currency_starts",
            "plan_id",
            "currency_code",
            "starts_at",
        ),
    )