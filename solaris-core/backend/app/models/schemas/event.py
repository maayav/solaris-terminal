"""Pydantic schemas for Event API."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventBase(BaseModel):
    """Base event schema with common fields."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="GDELT GlobalEventID")
    date: datetime = Field(..., description="Event date")

    # Event classification
    event_code: str = Field(..., description="CAMEO event code")
    event_base_code: str | None = Field(None, description="CAMEO event base code")
    event_root_code: str | None = Field(None, description="CAMEO event root code")
    quad_class: int | None = Field(None, ge=1, le=4, description="Quad class (1-4)")

    # Intensity
    goldstein_scale: float | None = Field(
        None, ge=-10, le=10, description="Goldstein intensity scale"
    )
    avg_tone: float | None = Field(
        None, ge=-100, le=100, description="Average tone of documents"
    )

    # Mention counts
    num_mentions: int = Field(default=1, ge=0, description="Number of mentions")
    num_sources: int = Field(default=1, ge=0, description="Number of sources")
    num_articles: int = Field(default=1, ge=0, description="Number of articles")


class EventActor(BaseModel):
    """Actor information schema."""

    model_config = ConfigDict(from_attributes=True)

    code: str | None = Field(None, description="CAMEO actor code")
    name: str | None = Field(None, description="Actor name")
    country_code: str | None = Field(None, description="Actor country code")


class EventLocation(BaseModel):
    """Event location schema."""

    model_config = ConfigDict(from_attributes=True)

    full_name: str | None = Field(None, description="Full location name")
    country_code: str | None = Field(None, description="Country code")
    adm1_code: str | None = Field(None, description="ADM1 code (state/province)")
    lat: float | None = Field(None, ge=-90, le=90, description="Latitude")
    lon: float | None = Field(None, ge=-180, le=180, description="Longitude")
    geo_type: int | None = Field(None, description="Geo type")


class EventResponse(EventBase):
    """Event response schema."""

    # Actors
    actor1: EventActor | None = Field(None, description="Primary actor")
    actor2: EventActor | None = Field(None, description="Secondary actor")

    # Location
    location: EventLocation | None = Field(None, description="Event location")

    # Source
    source_url: str | None = Field(None, description="Source document URL")
    source_name: str | None = Field(None, description="Source name")

    # Timestamps
    datetime_added: datetime = Field(..., description="When event was added to GDELT")
    created_at: datetime = Field(..., description="Record creation time")
    updated_at: datetime = Field(..., description="Record update time")

    @classmethod
    def from_orm(cls, obj: object) -> "EventResponse":
        """Create response from ORM model.
        
        Args:
            obj: Database model instance.
            
        Returns:
            EventResponse: API response model.
        """
        data = {
            "id": obj.id,
            "date": obj.date,
            "event_code": obj.event_code,
            "event_base_code": obj.event_base_code,
            "event_root_code": obj.event_root_code,
            "quad_class": obj.quad_class,
            "goldstein_scale": obj.goldstein_scale,
            "avg_tone": obj.avg_tone,
            "num_mentions": obj.num_mentions,
            "num_sources": obj.num_sources,
            "num_articles": obj.num_articles,
            "actor1": {
                "code": obj.actor1_code,
                "name": obj.actor1_name,
                "country_code": obj.actor1_country_code,
            } if obj.actor1_code else None,
            "actor2": {
                "code": obj.actor2_code,
                "name": obj.actor2_name,
                "country_code": obj.actor2_country_code,
            } if obj.actor2_code else None,
            "location": {
                "full_name": obj.action_geo_full_name,
                "country_code": obj.action_geo_country_code,
                "adm1_code": obj.action_geo_adm1_code,
                "lat": obj.action_geo_lat,
                "lon": obj.action_geo_lon,
                "geo_type": obj.action_geo_type,
            } if obj.action_geo_lat and obj.action_geo_lon else None,
            "source_url": obj.source_url,
            "source_name": obj.source_name,
            "datetime_added": obj.datetime_added,
            "created_at": obj.created_at,
            "updated_at": obj.updated_at,
        }
        return cls(**data)


class EventListResponse(BaseModel):
    """Paginated event list response."""

    items: list[EventResponse] = Field(..., description="List of events")
    total: int = Field(..., ge=0, description="Total number of events")
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, le=1000, description="Items per page")
    pages: int = Field(..., ge=0, description="Total number of pages")


class EventFilterParams(BaseModel):
    """Event filter query parameters."""

    model_config = ConfigDict(extra="ignore")

    # Date range
    start_date: datetime | None = Field(
        None, description="Filter events from this date"
    )
    end_date: datetime | None = Field(
        None, description="Filter events until this date"
    )

    # Location bounds
    min_lat: float | None = Field(None, ge=-90, le=90, description="Minimum latitude")
    max_lat: float | None = Field(None, ge=-90, le=90, description="Maximum latitude")
    min_lon: float | None = Field(
        None, ge=-180, le=180, description="Minimum longitude"
    )
    max_lon: float | None = Field(
        None, ge=-180, le=180, description="Maximum longitude"
    )

    # Country filter
    country_code: str | None = Field(None, description="Filter by country code")

    # Event classification
    event_code: str | None = Field(None, description="Filter by CAMEO event code")
    quad_class: int | None = Field(
        None, ge=1, le=4, description="Filter by quad class"
    )

    # Intensity range
    min_goldstein: float | None = Field(
        None, ge=-10, le=10, description="Minimum Goldstein scale"
    )
    max_goldstein: float | None = Field(
        None, ge=-10, le=10, description="Maximum Goldstein scale"
    )

    # Actor filters
    actor1_country: str | None = Field(
        None, description="Filter by actor 1 country code"
    )
    actor2_country: str | None = Field(
        None, description="Filter by actor 2 country code"
    )

    # Sorting
    sort_by: Literal["date", "goldstein_scale", "num_mentions", "avg_tone"] = Field(
        default="date", description="Sort field"
    )
    sort_order: Literal["asc", "desc"] = Field(
        default="desc", description="Sort order"
    )

    # Pagination
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=50, ge=1, le=500, description="Items per page")

    @field_validator('start_date', 'end_date', mode='before')
    @classmethod
    def parse_datetime(cls, v: Any) -> datetime | None:
        """Parse datetime from various formats including JavaScript ISO strings.

        Handles:
        - Already parsed datetime objects
        - Standard ISO 8601 strings
        - JavaScript Date.toISOString() format with milliseconds
        - URL-encoded strings from query params
        """
        if v is None:
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            # URL decode if needed
            from urllib.parse import unquote
            v = unquote(v)
            # Try to parse various ISO 8601 formats
            try:
                # Handle milliseconds format: 2026-01-25T11:14:10.723Z
                if '.' in v and v.endswith('Z'):
                    # Remove milliseconds and Z for consistent parsing
                    v = v.split('.')[0] + '+00:00'
                elif v.endswith('Z'):
                    v = v[:-1] + '+00:00'
                return datetime.fromisoformat(v)
            except ValueError:
                # Fallback: try parsing without timezone
                try:
                    return datetime.fromisoformat(v.replace('Z', '+00:00'))
                except ValueError:
                    # Last resort: truncate milliseconds if present
                    if '.' in v:
                        parts = v.split('.')
                        if len(parts) == 2:
                            ms_part = parts[1]
                            if '+' in ms_part:
                                ms_part = ms_part.split('+')[0]
                            elif '-' in ms_part:
                                ms_part = ms_part.split('-')[0]
                            v = parts[0] + '+00:00'
                            return datetime.fromisoformat(v)
                    raise
        raise ValueError(f"Unable to parse datetime from {v}")

    def has_location_filter(self) -> bool:
        """Check if location bounds are specified.
        
        Returns:
            bool: True if any location filter is set.
        """
        return any([
            self.min_lat is not None,
            self.max_lat is not None,
            self.min_lon is not None,
            self.max_lon is not None,
        ])

    def get_bounding_box(self) -> tuple[float, float, float, float] | None:
        """Get bounding box coordinates if all bounds are set.
        
        Returns:
            tuple | None: (min_lon, min_lat, max_lon, max_lat) or None.
        """
        if all([
            self.min_lat is not None,
            self.max_lat is not None,
            self.min_lon is not None,
            self.max_lon is not None,
        ]):
            return (self.min_lon, self.min_lat, self.max_lon, self.max_lat)
        return None
