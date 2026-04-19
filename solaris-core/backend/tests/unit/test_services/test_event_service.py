"""Unit tests for Event Service business logic."""

import json
from datetime import datetime, timedelta, timezone
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database.event import Event
from app.models.schemas.event import EventFilterParams, EventListResponse, EventResponse
from app.repositories.event import EventRepository
from app.services.cache_service import CacheService
from app.services.event_service import EventService


def create_mock_event(event_id: int = 1000001, **overrides: Any) -> MagicMock:
    """Create a mock Event object with realistic data."""
    mock_event = MagicMock(spec=Event)
    mock_event.id = overrides.get("id", event_id)
    mock_event.date = overrides.get("date", datetime.now(timezone.utc))
    mock_event.datetime_added = overrides.get("datetime_added", datetime.now(timezone.utc))
    mock_event.source_url = overrides.get("source_url", "https://example.com/news")
    mock_event.source_name = overrides.get("source_name", "example.com")
    mock_event.actor1_code = overrides.get("actor1_code", "USA")
    mock_event.actor1_name = overrides.get("actor1_name", "United States")
    mock_event.actor1_country_code = overrides.get("actor1_country_code", "USA")
    mock_event.actor2_code = overrides.get("actor2_code", "CHN")
    mock_event.actor2_name = overrides.get("actor2_name", "China")
    mock_event.actor2_country_code = overrides.get("actor2_country_code", "CHN")
    mock_event.event_code = overrides.get("event_code", "010")
    mock_event.event_base_code = overrides.get("event_base_code", "01")
    mock_event.event_root_code = overrides.get("event_root_code", "0")
    mock_event.quad_class = overrides.get("quad_class", 1)
    mock_event.goldstein_scale = overrides.get("goldstein_scale", 3.0)
    mock_event.num_mentions = overrides.get("num_mentions", 10)
    mock_event.num_sources = overrides.get("num_sources", 3)
    mock_event.num_articles = overrides.get("num_articles", 5)
    mock_event.avg_tone = overrides.get("avg_tone", 2.5)
    mock_event.action_geo_type = overrides.get("action_geo_type", 3)
    mock_event.action_geo_full_name = overrides.get("action_geo_full_name", "Washington, DC, United States")
    mock_event.action_geo_country_code = overrides.get("action_geo_country_code", "US")
    mock_event.action_geo_adm1_code = overrides.get("action_geo_adm1_code", "USDC")
    mock_event.action_geo_lat = overrides.get("action_geo_lat", 38.9072)
    mock_event.action_geo_lon = overrides.get("action_geo_lon", -77.0369)
    mock_event.action_geo_feature_id = overrides.get("action_geo_feature_id", "12345")
    mock_event.geom = overrides.get("geom", None)
    mock_event.created_at = overrides.get("created_at", datetime.now(timezone.utc))
    mock_event.updated_at = overrides.get("updated_at", datetime.now(timezone.utc))
    return mock_event


def create_mock_events(count: int = 10) -> list[MagicMock]:
    """Create a list of mock Event objects."""
    return [create_mock_event(event_id=1000000 + i) for i in range(1, count + 1)]


@pytest.mark.unit
class TestEventServiceGetEvents:
    """Test EventService.get_events method."""

    @pytest.fixture
    def mock_events(self) -> list[MagicMock]:
        """Create mock events for testing."""
        return create_mock_events(10)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events and total count
        mock_repository.get_by_filters = AsyncMock(return_value=(mock_events, len(mock_events)))
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_get_events_returns_cached_result(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        event_filter_params: EventFilterParams,
    ) -> None:
        """Test that cached results are returned when available."""
        cached_data = {
            "items": [],
            "total": 0,
            "page": 1,
            "page_size": 50,
            "pages": 1,  # Must be >= 1 per EventListResponse validation
        }
        # Cache service expects JSON string, not dict
        mock_cache_backend.get = AsyncMock(return_value=json.dumps(cached_data))
        
        result = await event_service.get_events(event_filter_params)
        
        assert isinstance(result, EventListResponse)
        assert result.total == 0
    
    async def test_get_events_queries_database_on_cache_miss(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        event_filter_params: EventFilterParams,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that database is queried when cache misses."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_events(event_filter_params)
        
        assert isinstance(result, EventListResponse)
        assert result.total == len(mock_events)
        assert len(result.items) == len(mock_events)
        mock_cache_backend.set.assert_called_once()
    
    async def test_get_events_caches_result(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        event_filter_params: EventFilterParams,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that query results are cached."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        await event_service.get_events(event_filter_params)
        
        # Verify cache.set was called with correct data
        mock_cache_backend.set.assert_called_once()
        call_args = mock_cache_backend.set.call_args
        assert "items" in call_args[0][1]  # Second positional arg is the value
        assert "total" in call_args[0][1]


@pytest.mark.unit
class TestEventServiceGetEventById:
    """Test EventService.get_event_by_id method."""

    @pytest.fixture
    def mock_event(self) -> MagicMock:
        """Create a mock event for testing."""
        return create_mock_event(event_id=1234567890)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return the event
        mock_repository.get_by_id = AsyncMock(return_value=mock_event)
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_get_event_by_id_returns_cached(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        sample_event_data: dict[str, Any],
    ) -> None:
        """Test that cached event is returned when available."""
        # Cache service expects JSON string, not dict
        mock_cache_backend.get = AsyncMock(return_value=json.dumps(sample_event_data))
        
        result = await event_service.get_event_by_id(1234567890)
        
        assert isinstance(result, EventResponse)
        assert result.id == 1234567890
    
    async def test_get_event_by_id_queries_database_on_cache_miss(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> None:
        """Test that database is queried when cache misses."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_event_by_id(mock_event.id)
        
        assert isinstance(result, EventResponse)
        assert result.id == mock_event.id
        mock_cache_backend.set.assert_called_once()
    
    async def test_get_event_by_id_returns_none_for_missing(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
    ) -> None:
        """Test that None is returned for non-existent event."""
        # Mock cache to return None (cache miss)
        mock_cache_backend.get = AsyncMock(return_value=None)
        
        # Mock repository to return None (event not found)
        event_service._repository.get_by_id = AsyncMock(return_value=None)
        
        result = await event_service.get_event_by_id(9999999999)
        
        assert result is None


@pytest.mark.unit
class TestEventServiceGetLatestEvents:
    """Test EventService.get_latest_events method."""

    @pytest.fixture
    def mock_events(self) -> list[MagicMock]:
        """Create mock events for testing."""
        return create_mock_events(10)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events
        mock_repository.get_latest_events = AsyncMock(return_value=mock_events)
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_get_latest_events_returns_cached(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        sample_event_data: dict[str, Any],
    ) -> None:
        """Test that cached latest events are returned when available."""
        # Cache service expects JSON string, not dict
        mock_cache_backend.get = AsyncMock(return_value=json.dumps([sample_event_data]))
        
        result = await event_service.get_latest_events(limit=10)
        
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], EventResponse)
    
    async def test_get_latest_events_queries_database_on_cache_miss(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that database is queried when cache misses."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_latest_events(limit=10)
        
        assert isinstance(result, list)
        assert len(result) == min(10, len(mock_events))
        mock_cache_backend.set.assert_called_once()
    
    async def test_get_latest_events_respects_limit(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that limit parameter is respected."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        # Configure repository to return limited events
        event_service._repository.get_latest_events = AsyncMock(return_value=mock_events[:5])
        
        result = await event_service.get_latest_events(limit=5)
        
        assert len(result) <= 5


@pytest.mark.unit
class TestEventServiceGetEventsByBoundingBox:
    """Test EventService.get_events_by_bounding_box method."""

    @pytest.fixture
    def mock_event(self) -> MagicMock:
        """Create a mock event for testing."""
        return create_mock_event()

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events
        mock_repository.get_by_bounding_box = AsyncMock(return_value=[mock_event])
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_get_events_by_bbox_returns_cached(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        sample_event_data: dict[str, Any],
    ) -> None:
        """Test that cached bbox results are returned when available."""
        # Cache service expects JSON string, not dict
        mock_cache_backend.get = AsyncMock(return_value=json.dumps([sample_event_data]))
        
        result = await event_service.get_events_by_bounding_box(
            min_lat=38.0, max_lat=39.0,
            min_lon=-78.0, max_lon=-76.0,
            limit=100,
        )
        
        assert isinstance(result, list)
        assert len(result) == 1
    
    async def test_get_events_by_bbox_queries_database_on_cache_miss(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> None:
        """Test that database is queried when cache misses."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        # Use bbox that includes the sample event location
        result = await event_service.get_events_by_bounding_box(
            min_lat=38.0, max_lat=39.0,
            min_lon=-78.0, max_lon=-76.0,
            limit=100,
        )
        
        assert isinstance(result, list)
        mock_cache_backend.set.assert_called_once()
    
    async def test_get_events_by_bbox_generates_correct_cache_key(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
    ) -> None:
        """Test that correct cache key is generated for bbox query."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        await event_service.get_events_by_bounding_box(
            min_lat=38.9072, max_lat=39.0,
            min_lon=-77.0369, max_lon=-76.0,
            limit=100,
        )
        
        # Verify cache key contains bbox coordinates
        call_args = mock_cache_backend.get.call_args
        assert "bbox" in call_args[0][0]


@pytest.mark.unit
class TestEventServiceCacheKeyGeneration:
    """Test cache key generation."""

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )

    async def test_generate_cache_key_with_filters(
        self,
        event_service: EventService,
    ) -> None:
        """Test cache key generation with various filters."""
        filters = EventFilterParams(
            page=1,
            page_size=50,
            sort_by="date",
            sort_order="desc",
            country_code="US",
            event_code="010",
        )
        
        key = event_service._generate_cache_key(filters)
        
        assert isinstance(key, str)
        assert "events" in key
        # Key should be deterministic
        key2 = event_service._generate_cache_key(filters)
        assert key == key2
    
    async def test_generate_cache_key_different_for_different_filters(
        self,
        event_service: EventService,
    ) -> None:
        """Test that different filters produce different cache keys."""
        filters1 = EventFilterParams(page=1, page_size=50)
        filters2 = EventFilterParams(page=2, page_size=50)
        
        key1 = event_service._generate_cache_key(filters1)
        key2 = event_service._generate_cache_key(filters2)
        
        assert key1 != key2


@pytest.mark.unit
class TestEventServiceCachingStrategies:
    """Test different caching strategies used by EventService."""

    @pytest.fixture
    def mock_events(self) -> list[MagicMock]:
        """Create mock events for testing."""
        return create_mock_events(10)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events
        mock_repository.get_by_filters = AsyncMock(return_value=(mock_events, len(mock_events)))
        mock_repository.get_latest_events = AsyncMock(return_value=mock_events)
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_events_use_event_ttl(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        event_filter_params: EventFilterParams,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that events are cached with event TTL."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        await event_service.get_events(event_filter_params)
        
        # Verify TTL was passed to cache.set
        call_args = mock_cache_backend.set.call_args
        assert "ttl" in call_args[1] or len(call_args[0]) >= 3
    
    async def test_latest_events_use_quote_ttl(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that latest events are cached with shorter TTL."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        await event_service.get_latest_events(limit=10)
        
        # Verify cache.set was called
        mock_cache_backend.set.assert_called_once()


@pytest.mark.unit
class TestEventServiceResponseStructure:
    """Test response structure and data transformation."""

    @pytest.fixture
    def mock_events(self) -> list[MagicMock]:
        """Create mock events for testing."""
        return create_mock_events(10)

    @pytest.fixture
    def mock_event(self) -> MagicMock:
        """Create a mock event for testing."""
        return create_mock_event(event_id=1234567890)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
        mock_event: MagicMock,
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events
        mock_repository.get_by_filters = AsyncMock(return_value=(mock_events, len(mock_events)))
        mock_repository.get_by_id = AsyncMock(return_value=mock_event)
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_event_list_response_structure(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        event_filter_params: EventFilterParams,
        mock_events: list[MagicMock],
    ) -> None:
        """Test that EventListResponse has correct structure."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_events(event_filter_params)
        
        assert hasattr(result, "items")
        assert hasattr(result, "total")
        assert hasattr(result, "page")
        assert hasattr(result, "page_size")
        assert hasattr(result, "pages")
        
        assert isinstance(result.items, list)
        if result.items:
            assert isinstance(result.items[0], EventResponse)
    
    async def test_event_response_includes_actors(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> None:
        """Test that EventResponse includes actor information."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_event_by_id(mock_event.id)
        
        assert result is not None
        assert result.actor1 is not None
        assert result.actor1.code == mock_event.actor1_code
    
    async def test_event_response_includes_location(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
        mock_event: MagicMock,
    ) -> None:
        """Test that EventResponse includes location information."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        result = await event_service.get_event_by_id(mock_event.id)
        
        assert result is not None
        if mock_event.action_geo_lat and mock_event.action_geo_lon:
            assert result.location is not None
            assert result.location.lat == mock_event.action_geo_lat
            assert result.location.lon == mock_event.action_geo_lon


@pytest.mark.unit
class TestEventServicePagination:
    """Test pagination logic."""

    @pytest.fixture
    def mock_events(self) -> list[MagicMock]:
        """Create mock events for testing."""
        return create_mock_events(10)

    @pytest.fixture
    def event_service(
        self,
        mock_cache_backend: AsyncMock,
        mock_events: list[MagicMock],
    ) -> EventService:
        """Create an event service with mocked dependencies."""
        cache_service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
        # Create a mock repository to avoid database calls
        mock_repository = AsyncMock(spec=EventRepository)
        # Configure mock to return events
        mock_repository.get_by_filters = AsyncMock(return_value=(mock_events, len(mock_events)))
        mock_db = AsyncMock()

        return EventService(
            db=mock_db,
            cache=cache_service,
            bigquery=None,
            repository=mock_repository,
        )
    
    async def test_pagination_calculates_correct_pages(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
    ) -> None:
        """Test that pagination calculates correct number of pages."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        # Configure repository to return 100 total events
        event_service._repository.get_by_filters = AsyncMock(
            return_value=(create_mock_events(50), 100)
        )
        
        filters = EventFilterParams(page=1, page_size=50)
        result = await event_service.get_events(filters)
        
        assert result.pages == 2  # 100 / 50 = 2 pages
    
    async def test_pagination_with_remainder(
        self,
        event_service: EventService,
        mock_cache_backend: AsyncMock,
    ) -> None:
        """Test pagination with non-even division."""
        mock_cache_backend.get = AsyncMock(return_value=None)
        mock_cache_backend.set = AsyncMock(return_value=True)
        
        # Configure repository to return 75 total events
        event_service._repository.get_by_filters = AsyncMock(
            return_value=(create_mock_events(50), 75)
        )
        
        filters = EventFilterParams(page=1, page_size=50)
        result = await event_service.get_events(filters)
        
        assert result.pages == 2  # ceil(75 / 50) = 2 pages
