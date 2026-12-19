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
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class ProvisioningAttempt(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "provisioning_attempts"

    order_item_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.order_items.id", ondelete="RESTRICT"),
        nullable=False,
    )

    provider_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.esim_providers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    attempt_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    provider_request_ref: Mapped[str | None] = mapped_column(
        String(180),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'processing'"),
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "attempt_number > 0",
            name="attempt_number_positive",
        ),

        CheckConstraint(
            "status IN ('processing', 'succeeded', 'failed', 'timeout')",
            name="valid_provisioning_status",
        ),

        CheckConstraint(
            """
            (status = 'processing' AND finished_at IS NULL)
            OR
            (status IN ('succeeded', 'failed', 'timeout')
             AND finished_at IS NOT NULL)
            """,
            name="provisioning_finished_at_consistency",
        ),

        UniqueConstraint(
            "order_item_id",
            "attempt_number",
            name="uq_provisioning_attempt_order_number",
        ),

        Index(
            "ix_provisioning_attempt_status_started",
            "status",
            "started_at",
        ),
    )