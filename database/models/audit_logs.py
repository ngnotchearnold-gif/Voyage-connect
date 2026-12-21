import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class AuditLog(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "audit_logs"

    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    entity_type: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    entity_id: Mapped[uuid.UUID | None] = mapped_column(
        nullable=True,
    )

    # "metadata" is reserved by SQLAlchemy, so the Python attribute
    # is event_metadata while the actual PostgreSQL column is metadata.
    event_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(action)) > 0",
            name="audit_log_action_not_empty",
        ),
        CheckConstraint(
            "length(trim(entity_type)) > 0",
            name="audit_log_entity_type_not_empty",
        ),
        CheckConstraint(
            "jsonb_typeof(metadata) = 'object'",
            name="audit_log_metadata_must_be_object",
        ),
        Index(
            "ix_audit_logs_entity_time",
            "entity_type",
            "entity_id",
            "created_at",
        ),
        Index(
            "ix_audit_logs_actor_time",
            "actor_user_id",
            "created_at",
        ),
    )