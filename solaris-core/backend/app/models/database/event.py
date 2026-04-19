"""Event model for GDELT events."""

from datetime import datetime

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import (
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database.base import Base


class Event(Base):
    """GDELT event model with PostGIS geometry support.
    
    Stores geopolitical events from GDELT with location data
    for spatial queries.
    """

    __tablename__ = "events"

    # Primary key - GDELT GlobalEventID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
        comment="GDELT GlobalEventID",
    )

    # Event timing
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
        comment="Event date from SQLDATE",
    )
    datetime_added: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="When event was added to GDELT",
    )

    # Event details
    source_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Source document URL",
    )
    source_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Source name/domain",
    )

    # Actor information
    actor1_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
        comment="Actor 1 CAMEO code",
    )
    actor1_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Actor 1 name",
    )
    actor1_country_code: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        index=True,
        comment="Actor 1 country code",
    )
    actor2_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
        comment="Actor 2 CAMEO code",
    )
    actor2_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Actor 2 name",
    )
    actor2_country_code: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        index=True,
        comment="Actor 2 country code",
    )

    # Event classification
    event_code: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
        comment="CAMEO event code",
    )
    event_base_code: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        comment="CAMEO event base code",
    )
    event_root_code: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        comment="CAMEO event root code",
    )

    # Quad class (1=Verbal cooperation, 2=Material cooperation,
    # 3=Verbal conflict, 4=Material conflict)
    quad_class: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        index=True,
        comment="Quad class (1-4)",
    )

    # Goldstein scale (-10 to +10)
    goldstein_scale: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        index=True,
        comment="Goldstein intensity scale",
    )

    # Mention counts
    num_mentions: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Number of mentions",
    )
    num_sources: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Number of sources",
    )
    num_articles: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Number of articles",
    )

    # Avg tone (-100 to +100)
    avg_tone: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        comment="Average tone of documents",
    )

    # Location data
    action_geo_type: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="Geo type (1=country, 2=US state, 3=US city, etc.)",
    )
    action_geo_full_name: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Full location name",
    )
    action_geo_country_code: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        index=True,
        comment="Location country code",
    )
    action_geo_adm1_code: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
        comment="ADM1 code (state/province)",
    )
    action_geo_lat: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        comment="Latitude",
    )
    action_geo_lon: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        comment="Longitude",
    )
    action_geo_feature_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        comment="Geonames feature ID",
    )

    # PostGIS geometry column
    geom: Mapped["WKBElement"] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True),
        nullable=True,
        comment="PostGIS geometry point",
    )

    # Indexes - including explicit GIST spatial index
    __table_args__ = (
        Index("idx_events_date", "date"),
        Index("idx_events_goldstein", "goldstein_scale"),
        Index("idx_events_quad_class", "quad_class"),
        Index("idx_events_actor1_country", "actor1_country_code"),
        Index("idx_events_actor2_country", "actor2_country_code"),
        Index("idx_events_geo_country", "action_geo_country_code"),
        Index("idx_events_event_code", "event_code"),
        # Explicit GIST index for spatial queries - CRITICAL for performance
        Index(
            "idx_events_geom_gist",
            "geom",
            postgresql_using="gist",
            postgresql_ops={"geom": "gist_geometry_ops_2d"},
        ),
    )

    def __repr__(self) -> str:
        """Return string representation.
        
        Returns:
            str: String representation.
        """
        return (
            f"<Event(id={self.id}, date={self.date}, "
            f"event_code={self.event_code}, goldstein={self.goldstein_scale})>"
        )
