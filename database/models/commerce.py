import uuid

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    CHAR,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class Order(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Customer purchase aggregate."""

    __tablename__ = "orders"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    order_number: Mapped[str] = mapped_column(
        String(40), nullable=False, unique=True
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey("app.currencies.code", ondelete="RESTRICT"),
        nullable=False,
    )

    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    __table_args__ = (
        CheckConstraint("subtotal >= 0", name="subtotal_nonnegative"),
        CheckConstraint("total >= 0", name="total_nonnegative"),
        Index("ix_orders_user_created", "user_id", "created_at"),
        Index("ix_orders_status", "status"),
    )


class OrderItem(UUIDPrimaryKeyMixin, Base):
    """Purchased package and supplier-offer snapshot."""

    __tablename__ = "order_items"

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    plan_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.plans.id", ondelete="RESTRICT"),
        nullable=True,
    )

    provider_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.provider_plans.id", ondelete="RESTRICT"),
        nullable=True,
    )

    quantity: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    line_total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    plan_name_snapshot: Mapped[str] = mapped_column(
        String(160), nullable=False
    )

    data_gb_snapshot: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 3), nullable=True
    )

    is_unlimited_snapshot: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )

    validity_days_snapshot: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    provider_sku_snapshot: Mapped[str | None] = mapped_column(
        String(160), nullable=True
    )

    wholesale_cost_snapshot: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 4), nullable=True
    )

    wholesale_currency_code_snapshot: Mapped[str | None] = mapped_column(
        CHAR(3),
        ForeignKey("app.currencies.code", ondelete="RESTRICT"),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint("quantity > 0", name="quantity_positive"),
        CheckConstraint("unit_price >= 0", name="unit_price_nonnegative"),
        CheckConstraint("line_total >= 0", name="line_total_nonnegative"),
        CheckConstraint(
            "validity_days_snapshot > 0",
            name="validity_days_positive",
        ),
        CheckConstraint(
            "wholesale_cost_snapshot IS NULL "
            "OR wholesale_cost_snapshot >= 0",
            name="wholesale_cost_nonnegative",
        ),
        CheckConstraint(
            "(is_unlimited_snapshot = TRUE AND data_gb_snapshot IS NULL) "
            "OR (is_unlimited_snapshot = FALSE "
            "AND data_gb_snapshot IS NOT NULL "
            "AND data_gb_snapshot > 0)",
            name="snapshot_data_matches_unlimited",
        ),
        Index("ix_order_items_order_id", "order_id"),
    )


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual payment attempt for an order."""

    __tablename__ = "payments"

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    gateway: Mapped[str] = mapped_column(
        String(40), nullable=False
    )

    gateway_account_ref: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    gateway_payment_ref: Mapped[str | None] = mapped_column(
        String(180), nullable=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey("app.currencies.code", ondelete="RESTRICT"),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(160), nullable=True
    )

    __table_args__ = (
        CheckConstraint("amount >= 0", name="amount_nonnegative"),
        Index(
            "uq_payments_gateway_reference",
            "gateway",
            "gateway_account_ref",
            "gateway_payment_ref",
            unique=True,
            postgresql_where=(gateway_payment_ref.is_not(None)),
        ),
        Index("ix_payments_order_created", "order_id", "created_at"),
    )


class PaymentWebhookEvent(UUIDPrimaryKeyMixin, Base):
    """Archive of inbound payment gateway events."""

    __tablename__ = "payment_webhook_events"

    payment_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.payments.id", ondelete="RESTRICT"),
        nullable=True,
    )

    gateway: Mapped[str] = mapped_column(
        String(40), nullable=False
    )

    external_event_id: Mapped[str] = mapped_column(
        String(180), nullable=False
    )

    event_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    signature_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False
    )

    processing_status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "gateway",
            "external_event_id",
            name="uq_webhook_gateway_event",
        ),
        Index(
            "ix_webhook_processing_received",
            "processing_status",
            "received_at",
        ),
    )


class Refund(UUIDPrimaryKeyMixin, Base):
    """Refund against an eligible payment."""

    __tablename__ = "refunds"

    payment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.payments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    gateway_ref: Mapped[str | None] = mapped_column(
        String(180), nullable=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        ForeignKey("app.currencies.code", ondelete="RESTRICT"),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint("amount > 0", name="amount_positive"),
        Index("ix_refunds_payment_id", "payment_id"),
    )