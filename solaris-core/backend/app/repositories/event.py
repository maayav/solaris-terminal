"""Event repository with specialized queries."""

from datetime import datetime
from typing import Any

from geoalchemy2 import functions as geo_func
from sqlalchemy import Select, and_, desc, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database.event import Event
from app.models.schemas.event import EventFilterParams
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository[Event]):
    """Repository for Event entity with specialized queries.
    
    Provides methods for filtering events by location, date,
    actors, and other GDELT-specific criteria.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository.
        
        Args:
            session: Database session.
        """
        super().__init__(session, Event)

    async def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Event]:
        """Get events within a date range.
        
        Args:
            start_date: Start of date range (inclusive).
            end_date: End of date range (inclusive).
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of events within the date range.
        """
        result = await self._session.execute(
            select(Event)
            .where(and_(Event.date >= start_date, Event.date <= end_date))
            .order_by(desc(Event.date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_bounding_box(
        self,
        min_lon: float,
        min_lat: float,
        max_lon: float,
        max_lat: float,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Event]:
        """Get events within a geographic bounding box.
        
        Uses PostGIS ST_Within for efficient spatial queries.
        
        Args:
            min_lon: Minimum longitude.
            min_lat: Minimum latitude.
            max_lon: Maximum longitude.
            max_lat: Maximum latitude.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of events within the bounding box.
        """
        # Create bounding box polygon
        bbox_wkt = (
            f"POLYGON(({min_lon} {min_lat}, {max_lon} {min_lat}, "
            f"{max_lon} {max_lat}, {min_lon} {max_lat}, {min_lon} {min_lat}))"
        )
        
        result = await self._session.execute(
            select(Event)
            .where(
                geo_func.ST_Within(
                    Event.geom,
                    geo_func.ST_GeomFromText(bbox_wkt, 4326),
                )
            )
            .order_by(desc(Event.date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_country(
        self,
        country_code: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Event]:
        """Get events by country code.
        
        Args:
            country_code: ISO country code.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of events in the specified country.
        """
        result = await self._session.execute(
            select(Event)
            .where(Event.action_geo_country_code == country_code)
            .order_by(desc(Event.date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_goldstein_range(
        self,
        min_score: float,
        max_score: float,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Event]:
        """Get events within Goldstein scale range.
        
        Args:
            min_score: Minimum Goldstein score (-10 to 10).
            max_score: Maximum Goldstein score (-10 to 10).
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            
        Returns:
            List of events within the Goldstein range.
        """
        result = await self._session.execute(
            select(Event)
            .where(
                and_(
                    Event.goldstein_scale >= min_score,
                    Event.goldstein_scale <= max_score,
                )
            )
            .order_by(desc(Event.goldstein_scale))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_filters(
        self,
        filters: EventFilterParams,
    ) -> tuple[list[Event], int]:
        """Get events matching filter criteria with pagination.
        
        Args:
            filters: Filter parameters.
            
        Returns:
            Tuple of (events list, total count).
        """
        # Build base query
        query = select(Event)
        count_query = select(func.count()).select_from(Event)
        
        # Apply filters
        query, count_query = self._apply_event_filters(
            query, count_query, filters
        )
        
        # Apply sorting
        sort_column = getattr(Event, filters.sort_by)
        if filters.sort_order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(sort_column)
        
        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        query = query.offset(offset).limit(filters.page_size)
        
        # Execute queries
        result = await self._session.execute(query)
        count_result = await self._session.execute(count_query)
        
        events = list(result.scalars().all())
        total = count_result.scalar_one()
        
        return events, total

    def _apply_event_filters(
        self,
        query: Select[tuple[Event]],
        count_query: Select[tuple[int]],
        filters: EventFilterParams,
    ) -> tuple[Select[tuple[Event]], Select[tuple[int]]]:
        """Apply filter conditions to queries.
        
        Args:
            query: Main select query.
            count_query: Count query.
            filters: Filter parameters.
            
        Returns:
            Tuple of (filtered query, filtered count query).
        """
        conditions = []
        
        # Date range
        if filters.start_date:
            conditions.append(Event.date >= filters.start_date)
        if filters.end_date:
            conditions.append(Event.date <= filters.end_date)
        
        # Location bounding box
        if filters.has_location_filter():
            bbox = filters.get_bounding_box()
            if bbox:
                min_lon, min_lat, max_lon, max_lat = bbox
                bbox_wkt = (
                    f"POLYGON(({min_lon} {min_lat}, {max_lon} {min_lat}, "
                    f"{max_lon} {max_lat}, {min_lon} {max_lat}, "
                    f"{min_lon} {min_lat}))"
                )
                conditions.append(
                    geo_func.ST_Within(
                        Event.geom,
                        geo_func.ST_GeomFromText(bbox_wkt, 4326),
                    )
                )
        
        # Country
        if filters.country_code:
            conditions.append(Event.action_geo_country_code == filters.country_code)
        
        # Event classification
        if filters.event_code:
            conditions.append(Event.event_code == filters.event_code)
        if filters.quad_class:
            conditions.append(Event.quad_class == filters.quad_class)
        
        # Goldstein scale
        if filters.min_goldstein is not None:
            conditions.append(Event.goldstein_scale >= filters.min_goldstein)
        if filters.max_goldstein is not None:
            conditions.append(Event.goldstein_scale <= filters.max_goldstein)
        
        # Actor countries
        if filters.actor1_country:
            conditions.append(Event.actor1_country_code == filters.actor1_country)
        if filters.actor2_country:
            conditions.append(Event.actor2_country_code == filters.actor2_country)
        
        # Apply conditions
        if conditions:
            where_clause = and_(*conditions)
            query = query.where(where_clause)
            count_query = count_query.where(where_clause)
        
        return query, count_query

    async def get_latest_events(
        self,
        *,
        limit: int = 100,
    ) -> list[Event]:
        """Get most recent events.
        
        Args:
            limit: Maximum number of events to return.
            
        Returns:
            List of most recent events.
        """
        result = await self._session.execute(
            select(Event)
            .order_by(desc(Event.date))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_date(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> int:
        """Count events in date range.
        
        Args:
            start_date: Start of date range.
            end_date: End of date range.
            
        Returns:
            Number of events in the range.
        """
        result = await self._session.execute(
            select(func.count())
            .select_from(Event)
            .where(and_(Event.date >= start_date, Event.date <= end_date))
        )
        return result.scalar_one()

    async def get_event_statistics(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> dict[str, Any]:
        """Get event statistics for a date range.
        
        Args:
            start_date: Start of date range.
            end_date: End of date range.
            
        Returns:
            Dictionary with statistics.
        """
        result = await self._session.execute(
            select(
                func.count().label("total_events"),
                func.avg(Event.goldstein_scale).label("avg_goldstein"),
                func.avg(Event.avg_tone).label("avg_tone"),
                func.sum(Event.num_mentions).label("total_mentions"),
            )
            .where(and_(Event.date >= start_date, Event.date <= end_date))
        )
        row = result.one()
        
        return {
            "total_events": row.total_events or 0,
            "avg_goldstein": float(row.avg_goldstein) if row.avg_goldstein else None,
            "avg_tone": float(row.avg_tone) if row.avg_tone else None,
            "total_mentions": row.total_mentions or 0,
        }

    async def bulk_upsert(
        self,
        events_data: list[dict[str, Any]],
    ) -> dict[str, int]:
        """Bulk upsert events using PostgreSQL ON CONFLICT.
        
        This is significantly more efficient than individual
        insert/update operations for large datasets.
        
        Args:
            events_data: List of event dictionaries.
            
        Returns:
            Dictionary with inserted and updated counts.
        """
        if not events_data:
            return {"inserted": 0, "updated": 0}

        # Prepare insert statement with ON CONFLICT DO UPDATE
        stmt = insert(Event).values(events_data)
        
        # Define update columns (all except primary key and created_at)
        update_dict = {
            c.name: c for c in stmt.excluded 
            if c.name not in ("id", "created_at")
        }
        
        upsert_stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_=update_dict,
        )
        
        result = await self._session.execute(upsert_stmt)
        
        # PostgreSQL returns total row count (inserted + updated)
        total_rows = result.rowcount
        
        # Estimate inserted vs updated based on whether events existed
        # This is approximate; for exact counts we'd need to query first
        return {
            "inserted": total_rows,  # Approximate
            "updated": 0,  # Will be refined by caller if needed
            "total": total_rows,
        }

    async def bulk_insert(
        self,
        events_data: list[dict[str, Any]],
    ) -> int:
        """Bulk insert events ignoring conflicts.
        
        More efficient than upsert when you know events don't exist.
        
        Args:
            events_data: List of event dictionaries.
            
        Returns:
            Number of rows inserted.
        """
        if not events_data:
            return 0

        stmt = insert(Event).values(events_data)
        stmt = stmt.on_conflict_do_nothing(index_elements=["id"])
        
        result = await self._session.execute(stmt)
        return result.rowcount
