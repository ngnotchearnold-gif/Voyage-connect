from sqlalchemy import (
    CHAR,
    Boolean,
    CheckConstraint,
    ForeignKey,
    SmallInteger,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import (
    Base,
)


class Country(Base):
    """ISO 3166-1 alpha-2 country reference data."""

    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(
        CHAR(2),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        unique=True,
    )

    default_currency_code: Mapped[str | None] = mapped_column(
        CHAR(3),
        ForeignKey(
            "app.currencies.code",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )


class Currency(Base):
    """ISO 4217 currency reference data."""

    __tablename__ = "currencies"

    code: Mapped[str] = mapped_column(
        CHAR(3),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    minor_unit: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    __table_args__ = (
        CheckConstraint(
            "minor_unit BETWEEN 0 AND 4",
            name="minor_unit_range",
        ),
    )