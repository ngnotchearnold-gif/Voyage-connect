import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class EsimProfile(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "esim_profiles"

    order_item_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.order_items.id", ondelete="RESTRICT"),
        nullable=False,
    )

    unit_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    provider_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.esim_providers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    traveller_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.travellers.id", ondelete="RESTRICT"),
        nullable=True,
    )

    provider_profile_ref: Mapped[str | None] = mapped_column(
        String(180),
        nullable=True,
    )

    # Encrypted eSIM credentials. Never store plaintext secrets.
    iccid_encrypted: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False,
    )

    smdp_address: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    activation_code_encrypted: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False,
    )

    qr_payload_encrypted: Mapped[bytes | None] = mapped_column(
        LargeBinary,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'allocated'"),
    )

    allocated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "unit_number > 0",
            name="unit_number_positive",
        ),
        CheckConstraint(
            """
            status IN (
                'allocated',
                'assigned',
                'installed',
                'active',
                'expired',
                'revoked'
            )
            """,
            name="valid_esim_profile_status",
        ),
        CheckConstraint(
            """
            (
                status = 'allocated'
                AND traveller_id IS NULL
            )
            OR
            (
                status IN ('assigned', 'installed', 'active')
                AND traveller_id IS NOT NULL
            )
            OR
            status IN ('expired', 'revoked')
            """,
            name="esim_assignment_status_consistency",
        ),
        UniqueConstraint(
            "order_item_id",
            "unit_number",
            name="uq_esim_profile_order_item_unit",
        ),
        Index(
            "ix_esim_profiles_provider_id",
            "provider_id",
        ),
        Index(
            "ix_esim_profiles_traveller_id",
            "traveller_id",
        ),
    )