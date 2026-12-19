import uuid

from sqlalchemy import (
    CHAR,
    ForeignKey,
    Index,
    String,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class City(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "cities"

    country_code: Mapped[str] = mapped_column(
        CHAR(2),
        ForeignKey("app.countries.code", ondelete="RESTRICT"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(140),
        nullable=False,
    )

    timezone: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0",
            name="city_name_not_empty",
        ),
        CheckConstraint(
            "length(trim(timezone)) > 0",
            name="city_timezone_not_empty",
        ),
        Index(
            "ix_cities_country_name",
            "country_code",
            "name",
        ),
    )