"""Event service for business logic."""

import hashlib
import json
from datetime import datetime, timedelta
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.bigquery_client import BigQueryClient
from app.config import settings
from app.models.database.event import Event
from app.models.schemas.event import EventFilterParams, EventListResponse, EventResponse
from app.repositories.event import EventRepository
from app.services.cache_service import CacheService

logger = structlog.get_logger()


class EventService:
    """Service for event-related business logic.
    
    Handles event retrieval, filtering, caching, and ingestion
    from BigQuery to local PostgreSQL.
    """

    def __init__(
        self,
        db: AsyncSession,
        cache: CacheService,
        bigquery: BigQueryClient | None = None,
        repository: EventRepository | None = None,
    ) -> None:
        """Initialize service.
        
        Args:
            db: Database session.
            cache: Cache service for caching.
            bigquery: BigQuery client for data ingestion.
            repository: Optional repository instance for testing.
        """
        self._db = db
        self._cache = cache
        self._bigquery = bigquery
        self._repository = repository if repository is not None else EventRepository(db)

    async def get_events(
        self,
        filters: EventFilterParams,
    ) -> EventListResponse:
        """Get events with filtering and pagination.
        
        First checks cache, then falls back to database query.
        
        Args:
            filters: Filter parameters.
            
        Returns:
            Paginated list of events.
        """
        # Generate cache key from filters
        cache_key = self._generate_cache_key(filters)

        # Try cache first using get_or_set pattern
        cached_data = await self._cache.get(cache_key)
        if cached_data:
            logger.debug("events_cache_hit", cache_key=cache_key)
            return EventListResponse(**cached_data)

        # Query database
        logger.debug("events_cache_miss", cache_key=cache_key)
        events, total = await self._repository.get_by_filters(filters)

        # Calculate pagination (ensure at least 1 page when there are results)
        pages = max(1, (total + filters.page_size - 1) // filters.page_size) if total > 0 else 0

        # Build response
        response = EventListResponse(
            items=[EventResponse.from_orm(e) for e in events],
            total=total,
            page=filters.page,
            page_size=filters.page_size,
            pages=pages,
        )

        # Cache the result using config TTL
        await self._cache.set(
            cache_key,
            response.model_dump(mode="json"),
            ttl=settings.cache.event_ttl_seconds,
        )

        return response

    async def get_event_by_id(self, event_id: int) -> EventResponse | None:
        """Get single event by ID.
        
        Args:
            event_id: Event ID.
            
        Returns:
            Event response or None if not found.
        """
        cache_key = self._cache.key("event", str(event_id))
        
        # Try cache first
        cached = await self._cache.get(cache_key)
        if cached:
            return EventResponse(**cached)

        # Query database
        event = await self._repository.get_by_id(event_id)
        if not event:
            return None

        response = EventResponse.from_orm(event)

        # Cache the result
        await self._cache.set(
            cache_key,
            response.model_dump(mode="json"),
            ttl=settings.cache.event_ttl_seconds,
        )

        return response

    async def get_latest_events(
        self,
        limit: int = 100,
    ) -> list[EventResponse]:
        """Get most recent events.
        
        Args:
            limit: Maximum number of events.
            
        Returns:
            List of recent events.
        """
        cache_key = self._cache.key("events", "latest", str(limit))
        
        cached = await self._cache.get(cache_key)
        if cached:
            return [EventResponse(**e) for e in cached]

        events = await self._repository.get_latest_events(limit=limit)
        response = [EventResponse.from_orm(e) for e in events]

        # Cache for shorter TTL since this changes frequently
        # Use quote TTL (short) for latest events
        await self._cache.set(
            cache_key,
            [e.model_dump(mode="json") for e in response],
            ttl=settings.cache.quote_ttl_seconds,
        )

        return response

    async def get_events_by_bounding_box(
        self,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float,
        limit: int = 500,
    ) -> list[EventResponse]:
        """Get events within geographic bounds.
        
        Args:
            min_lat: Minimum latitude.
            max_lat: Maximum latitude.
            min_lon: Minimum longitude.
            max_lon: Maximum longitude.
            limit: Maximum number of events.
            
        Returns:
            List of events in the bounding box.
        """
        cache_key = self._cache.key(
            "events", "bbox",
            f"{min_lat:.4f}", f"{max_lat:.4f}",
            f"{min_lon:.4f}", f"{max_lon:.4f}",
            str(limit)
        )
        
        cached = await self._cache.get(cache_key)
        if cached:
            return [EventResponse(**e) for e in cached]

        events = await self._repository.get_by_bounding_box(
            min_lon=min_lon,
            min_lat=min_lat,
            max_lon=max_lon,
            max_lat=max_lat,
            limit=limit,
        )
        response = [EventResponse.from_orm(e) for e in events]

        await self._cache.set(
            cache_key,
            [e.model_dump(mode="json") for e in response],
            ttl=settings.cache.event_ttl_seconds,
        )

        return response

    async def ingest_recent_events(self, hours: int = 24) -> dict[str, Any]:
        """Ingest recent events from BigQuery to PostgreSQL.
        
        This is typically called by a background scheduler task.
        Uses bulk upsert for efficient ingestion.
        
        Args:
            hours: Number of hours to look back.
            
        Returns:
            Ingestion statistics.
        """
        if not self._bigquery:
            raise RuntimeError("BigQuery client not configured")

        logger.info(
            "event_ingestion_started",
            hours=hours,
            bigquery_project=self._bigquery._config.project_id if self._bigquery else None,
        )

        try:
            # Fetch from BigQuery
            logger.debug("fetching_events_from_bigquery", hours=hours)
            events_data = await self._bigquery.fetch_recent_events(hours=hours)

            if not events_data:
                logger.info("event_ingestion_no_data", hours=hours)
                return {"ingested": 0, "updated": 0, "errors": 0, "total_processed": 0}

            logger.info("events_fetched_from_bigquery", count=len(events_data))

            # Transform all events for database
            db_events = []
            errors = 0
            transform_errors = []
            
            for idx, event_data in enumerate(events_data):
                try:
                    db_data = self._transform_event_data(event_data)
                    db_events.append(db_data)
                except Exception as e:
                    error_info = {
                        "index": idx,
                        "event_id": event_data.get("id"),
                        "error": str(e),
                    }
                    transform_errors.append(error_info)
                    logger.error(
                        "event_transform_error",
                        event_id=event_data.get("id"),
                        error=str(e),
                        error_type=type(e).__name__,
                    )
                    errors += 1

            logger.info("events_transformed", success=len(db_events), failed=errors)

            # Bulk upsert all events in a single operation
            ingested = 0
            if db_events:
                try:
                    logger.debug("starting_bulk_upsert", count=len(db_events))
                    result = await self._repository.bulk_upsert(db_events)
                    ingested = result.get("total", 0)
                    logger.info("bulk_upsert_completed", ingested=ingested)
                except Exception as e:
                    logger.error(
                        "bulk_upsert_failed",
                        error=str(e),
                        error_type=type(e).__name__,
                        event_count=len(db_events),
                    )
                    raise
            else:
                logger.warning("no_events_to_upsert")

            # Invalidate relevant caches
            try:
                await self._invalidate_event_caches()
                logger.debug("event_caches_invalidated")
            except Exception as e:
                logger.warning("cache_invalidation_failed", error=str(e))

            total_count = len(events_data)
            success_rate = 0.0
            if total_count > 0:
                success_rate = ((total_count - errors) / total_count) * 100

            stats = {
                "ingested": ingested,
                "updated": 0,
                "errors": errors,
                "total_processed": total_count,
                "transform_success_rate": f"{success_rate:.1f}%",
            }

            logger.info("event_ingestion_completed", **stats)
            return stats

        except Exception as e:
            logger.error(
                "event_ingestion_failed",
                error=str(e),
                error_type=type(e).__name__,
                hours=hours,
            )
            raise

    def _transform_event_data(self, event_data: dict[str, Any]) -> dict[str, Any]:
        """Transform BigQuery event data to database format.
        
        Args:
            event_data: Raw event data from BigQuery.
            
        Returns:
            Transformed data for database insertion.
        """
        db_data = {
            "id": event_data["id"],
            "date": event_data["date"],
            "datetime_added": event_data["datetime_added"],
            "source_url": event_data.get("source_url"),
            "source_name": self._extract_domain(event_data.get("source_url")),
            "actor1_code": event_data.get("actor1_code"),
            "actor1_name": event_data.get("actor1_name"),
            "actor1_country_code": event_data.get("actor1_country_code"),
            "actor2_code": event_data.get("actor2_code"),
            "actor2_name": event_data.get("actor2_name"),
            "actor2_country_code": event_data.get("actor2_country_code"),
            "event_code": event_data["event_code"],
            "event_base_code": event_data.get("event_base_code"),
            "event_root_code": event_data.get("event_root_code"),
            "quad_class": event_data.get("quad_class"),
            "goldstein_scale": event_data.get("goldstein_scale"),
            "num_mentions": event_data.get("num_mentions", 1),
            "num_sources": event_data.get("num_sources", 1),
            "num_articles": event_data.get("num_articles", 1),
            "avg_tone": event_data.get("avg_tone"),
            "action_geo_type": event_data.get("action_geo_type"),
            "action_geo_full_name": event_data.get("action_geo_full_name"),
            "action_geo_country_code": event_data.get("action_geo_country_code"),
            "action_geo_adm1_code": event_data.get("action_geo_adm1_code"),
            "action_geo_lat": event_data.get("action_geo_lat"),
            "action_geo_lon": event_data.get("action_geo_lon"),
            "action_geo_feature_id": event_data.get("action_geo_feature_id"),
        }

        # Add PostGIS geometry if coordinates available
        lat = event_data.get("action_geo_lat")
        lon = event_data.get("action_geo_lon")
        if lat is not None and lon is not None:
            from geoalchemy2 import WKTElement
            db_data["geom"] = WKTElement(f"POINT({lon} {lat})", srid=4326)

        return db_data

    def _extract_domain(self, url: str | None) -> str | None:
        """Extract domain from URL.
        
        Args:
            url: Source URL.
            
        Returns:
            Domain name or None.
        """
        if not url:
            return None
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except Exception:
            return None

    def _generate_cache_key(self, filters: EventFilterParams) -> str:
        """Generate cache key from filter parameters.
        
        Args:
            filters: Filter parameters.
            
        Returns:
            Hash string for cache key.
        """
        # Convert filters to dict and sort keys for consistency
        filter_dict = filters.model_dump(exclude_none=True)
        filter_json = json.dumps(filter_dict, sort_keys=True, default=str)
        return self._cache.key("events", "list", hashlib.sha256(filter_json.encode()).hexdigest())

    async def _invalidate_event_caches(self) -> None:
        """Invalidate event-related caches after ingestion."""
        # This would need pattern-based deletion in cache service
        # For now, we rely on TTL expiration
        pass
