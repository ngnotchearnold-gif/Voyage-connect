import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class IdempotencyKey(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "idempotency_keys"

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    scope: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    key: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    request_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    # Stores the response for replaying completed requests.
    # Never store passwords, payment credentials, or other secrets here.
    response_data: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "length(scope) > 0",
            name="scope_not_empty",
        ),
        CheckConstraint(
            "length(key) > 0",
            name="key_not_empty",
        ),
        CheckConstraint(
            "length(request_hash) = 64",
            name="request_hash_length",
        ),

        # Authenticated requests:
        # One key per user and scope.
        Index(
            "uq_idempotency_user_scope_key",
            "user_id",
            "scope",
            "key",
            unique=True,
            postgresql_where=text("user_id IS NOT NULL"),
        ),

        # Anonymous requests:
        # One key per scope across anonymous requests.
        Index(
            "uq_idempotency_anonymous_scope_key",
            "scope",
            "key",
            unique=True,
            postgresql_where=text("user_id IS NULL"),
        ),

        # Supports efficient cleanup of expired keys.
        Index(
            "ix_idempotency_keys_expires_at",
            "expires_at",
        ),
    )