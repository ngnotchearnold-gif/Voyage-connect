import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    String,
    literal_column,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base, UUIDPrimaryKeyMixin


class TransitZone(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "transit_zones"

    city_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app.cities.id", ondelete="RESTRICT"),
        nullable=False,
    )

    zone_name: Mapped[str] = mapped_column(
        String(160),
        nullable=False,
    )

    zone_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    latitude: Mapped[float | None] = mapped_column(
        Numeric(9, 6),
        nullable=True,
    )

    longitude: Mapped[float | None] = mapped_column(
        Numeric(9, 6),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(zone_name)) > 0",
            name="transit_zone_name_not_empty",
        ),
        CheckConstraint(
            "length(trim(zone_type)) > 0",
            name="transit_zone_type_not_empty",
        ),
        CheckConstraint(
            "latitude IS NULL OR latitude BETWEEN -90 AND 90",
            name="transit_zone_latitude_valid",
        ),
        CheckConstraint(
            "longitude IS NULL OR longitude BETWEEN -180 AND 180",
            name="transit_zone_longitude_valid",
        ),
        CheckConstraint(
            """
            (latitude IS NULL AND longitude IS NULL)
            OR
            (latitude IS NOT NULL AND longitude IS NOT NULL)
            """,
            name="transit_zone_coordinates_complete",
        ),
        Index(
            "ix_transit_zones_city",
            "city_id",
        ),
        Index(
            "uq_transit_zones_city_name_type",
            "city_id",
            literal_column("lower(trim(zone_name))"),
            "zone_type",
            unique=True,
        ),
    )