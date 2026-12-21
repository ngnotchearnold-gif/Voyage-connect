from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin, TimestampMixin


class Traveller(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "travellers"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("app.users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    email: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True,
    )

    phone_number: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    __table_args__ = (
        Index("ix_travellers_user_created", "user_id", "created_at"),
    )