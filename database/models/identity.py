import uuid

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class User(
    UUIDPrimaryKeyMixin,
    TimestampMixin,
    Base,
):
    """Voyage Connect customer and staff accounts."""

    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    nationality_country_code: Mapped[str | None] = mapped_column(
        CHAR(2),
        ForeignKey(
            "app.countries.code",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    preferred_currency_code: Mapped[str | None] = mapped_column(
        CHAR(3),
        ForeignKey(
            "app.currencies.code",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "email = lower(email)",
            name="email_lowercase",
        ),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email!r})>"


class Role(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Defines system access roles."""

    __tablename__ = "roles"

    code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )


class UserRole(Base):
    """Associates users with their assigned roles."""

    __tablename__ = "user_roles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.users.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    role_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.roles.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    assigned_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey(
            "app.users.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    __table_args__ = (
        Index(
            "ix_user_roles_role_id",
            "role_id",
        ),
    )


class EmailVerification(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Stores hashed email verification codes."""

    __tablename__ = "email_verifications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.users.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    otp_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    attempts: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        server_default="0",
    )

    consumed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "attempts >= 0",
            name="attempts_nonnegative",
        ),
        Index(
            "ix_email_verifications_user_expires",
            "user_id",
            "expires_at",
        ),
    )


class UserSession(
    UUIDPrimaryKeyMixin,
    Base,
):
    """Stores refresh-token session records."""

    __tablename__ = "user_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "app.users.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    refresh_token_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
    )

    device_label: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        Index(
            "ix_user_sessions_user_expires",
            "user_id",
            "expires_at",
        ),
    )