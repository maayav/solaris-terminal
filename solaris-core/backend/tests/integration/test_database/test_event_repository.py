"""Integration tests for Event Repository."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database.event import Event
from app.models.schemas.event import EventFilterParams
from app.repositories.event import EventRepository


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryBasicOperations:
    """Test basic CRUD operations."""
    
    async def test_create_event(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test creating an event."""
        repository = EventRepository(db_session)
        
        event_data = event_factory.build()
        event = await repository.create(event_data)
        
        assert event.id is not None
        assert event.event_code == event_data["event_code"]
    
    async def test_get_by_id_existing(
        self,
        db_session: AsyncSession,
        sample_event: Event,
    ) -> None:
        """Test getting an existing event by ID."""
        repository = EventRepository(db_session)
        
        result = await repository.get_by_id(sample_event.id)
        
        assert result is not None
        assert result.id == sample_event.id
    
    async def test_get_by_id_nonexistent(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test getting a non-existent event by ID."""
        repository = EventRepository(db_session)
        
        # Use a valid int32 value that doesn't exist (max int32 is 2,147,483,647)
        result = await repository.get_by_id(999999999)
        
        assert result is None
    
    async def test_get_all_with_pagination(
        self,
        db_session: AsyncSession,
        sample_events: list[Event],
    ) -> None:
        """Test getting all events with pagination."""
        repository = EventRepository(db_session)
        
        result = await repository.get_all(skip=0, limit=5)
        
        assert len(result) <= 5
    
    async def test_count_events(
        self,
        db_session: AsyncSession,
        sample_events: list[Event],
    ) -> None:
        """Test counting events."""
        repository = EventRepository(db_session)
        
        count = await repository.count()
        
        assert count == len(sample_events)
    
    async def test_exists_existing(
        self,
        db_session: AsyncSession,
        sample_event: Event,
    ) -> None:
        """Test checking existence of existing event."""
        repository = EventRepository(db_session)
        
        exists = await repository.exists(sample_event.id)
        
        assert exists is True
    
    async def test_exists_nonexistent(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test checking existence of non-existent event."""
        repository = EventRepository(db_session)
        
        # Use a valid int32 value that doesn't exist (max int32 is 2,147,483,647)
        exists = await repository.exists(999999999)
        
        assert exists is False


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryDateQueries:
    """Test date-based queries."""
    
    async def test_get_by_date_range(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting events by date range."""
        repository = EventRepository(db_session)
        
        # Create events with different dates (use timezone-aware datetime)
        now = datetime.now(timezone.utc)
        await event_factory.create(db_session, date=now - timedelta(days=1))
        await event_factory.create(db_session, date=now)
        await event_factory.create(db_session, date=now + timedelta(days=1))
        
        start_date = now - timedelta(hours=12)
        end_date = now + timedelta(hours=12)
        
        result = await repository.get_by_date_range(start_date, end_date)
        
        assert len(result) >= 1
        for event in result:
            # Make event.date timezone-aware if it's naive
            event_date = event.date
            if event_date.tzinfo is None:
                event_date = event_date.replace(tzinfo=timezone.utc)
            assert start_date <= event_date <= end_date
    
    async def test_get_by_date_range_empty_result(
        self,
        db_session: AsyncSession,
        sample_events: list[Event],
    ) -> None:
        """Test date range with no matching events."""
        repository = EventRepository(db_session)
        
        start_date = datetime(2000, 1, 1)
        end_date = datetime(2000, 1, 2)
        
        result = await repository.get_by_date_range(start_date, end_date)
        
        assert len(result) == 0
    
    async def test_get_by_date_range_with_pagination(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test date range query with pagination."""
        repository = EventRepository(db_session)
        
        now = datetime.utcnow()
        for i in range(5):
            await event_factory.create(db_session, date=now - timedelta(hours=i))
        
        result = await repository.get_by_date_range(
            now - timedelta(days=1),
            now + timedelta(days=1),
            skip=0,
            limit=3,
        )
        
        assert len(result) <= 3
    
    async def test_count_by_date(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test counting events by date range."""
        repository = EventRepository(db_session)
        
        now = datetime.utcnow()
        await event_factory.create(db_session, date=now)
        await event_factory.create(db_session, date=now)
        
        count = await repository.count_by_date(
            now - timedelta(days=1),
            now + timedelta(days=1),
        )
        
        assert count >= 2


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryGeographicQueries:
    """Test geographic queries."""
    
    async def test_get_by_bounding_box(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting events by bounding box."""
        repository = EventRepository(db_session)
        
        # Create event with specific location
        await event_factory.create(
            db_session,
            action_geo_lat=38.9072,
            action_geo_lon=-77.0369,
        )
        
        result = await repository.get_by_bounding_box(
            min_lon=-78.0,
            min_lat=38.0,
            max_lon=-76.0,
            max_lat=39.0,
        )
        
        assert len(result) >= 1
    
    async def test_get_by_bounding_box_empty_result(
        self,
        db_session: AsyncSession,
        sample_events: list[Event],
    ) -> None:
        """Test bounding box with no matching events."""
        repository = EventRepository(db_session)
        
        result = await repository.get_by_bounding_box(
            min_lon=0.0,
            min_lat=0.0,
            max_lon=1.0,
            max_lat=1.0,
        )
        
        assert len(result) == 0
    
    async def test_get_by_country(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting events by country code."""
        repository = EventRepository(db_session)
        
        await event_factory.create(
            db_session,
            action_geo_country_code="US",
        )
        
        result = await repository.get_by_country("US")
        
        assert len(result) >= 1
        for event in result:
            assert event.action_geo_country_code == "US"


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryFilterQueries:
    """Test filter-based queries."""
    
    async def test_get_by_filters_with_country(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by country."""
        repository = EventRepository(db_session)
        
        await event_factory.create(
            db_session,
            action_geo_country_code="US",
        )
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            country_code="US",
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
        for event in events:
            assert event.action_geo_country_code == "US"
    
    async def test_get_by_filters_with_event_code(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by event code."""
        repository = EventRepository(db_session)
        
        await event_factory.create(db_session, event_code="010")
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            event_code="010",
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
        for event in events:
            assert event.event_code == "010"
    
    async def test_get_by_filters_with_quad_class(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by quad class."""
        repository = EventRepository(db_session)
        
        await event_factory.create(db_session, quad_class=1)
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            quad_class=1,
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
        for event in events:
            assert event.quad_class == 1
    
    async def test_get_by_filters_with_goldstein_range(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by Goldstein scale range."""
        repository = EventRepository(db_session)
        
        await event_factory.create(db_session, goldstein_scale=3.0)
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            min_goldstein=0.0,
            max_goldstein=5.0,
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
        for event in events:
            assert 0.0 <= event.goldstein_scale <= 5.0
    
    async def test_get_by_filters_with_actor_countries(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by actor countries."""
        repository = EventRepository(db_session)
        
        await event_factory.create(
            db_session,
            actor1_country_code="USA",
            actor2_country_code="CHN",
        )
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            actor1_country="USA",
            actor2_country="CHN",
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
        for event in events:
            assert event.actor1_country_code == "USA"
            assert event.actor2_country_code == "CHN"
    
    async def test_get_by_filters_with_date_range(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filtering events by date range."""
        repository = EventRepository(db_session)
        
        now = datetime.utcnow()
        await event_factory.create(db_session, date=now)
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            start_date=now - timedelta(days=1),
            end_date=now + timedelta(days=1),
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert total >= 1
    
    async def test_get_by_filters_with_pagination(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filter query with pagination."""
        repository = EventRepository(db_session)
        
        # Create multiple events
        for _ in range(10):
            await event_factory.create(db_session)
        
        filters = EventFilterParams(
            page=1,
            page_size=5,
        )
        
        events, total = await repository.get_by_filters(filters)
        
        assert len(events) <= 5
        assert total >= 10
    
    async def test_get_by_filters_with_sorting(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test filter query with sorting."""
        repository = EventRepository(db_session)
        
        await event_factory.create(db_session, goldstein_scale=1.0)
        await event_factory.create(db_session, goldstein_scale=5.0)
        
        filters = EventFilterParams(
            page=1,
            page_size=50,
            sort_by="goldstein_scale",
            sort_order="desc",
        )
        
        events, _ = await repository.get_by_filters(filters)
        
        goldstein_values = [e.goldstein_scale for e in events if e.goldstein_scale is not None]
        assert goldstein_values == sorted(goldstein_values, reverse=True)


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryLatestEvents:
    """Test latest events query."""
    
    async def test_get_latest_events(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting latest events."""
        repository = EventRepository(db_session)
        
        now = datetime.utcnow()
        await event_factory.create(db_session, date=now - timedelta(hours=2))
        await event_factory.create(db_session, date=now - timedelta(hours=1))
        await event_factory.create(db_session, date=now)
        
        result = await repository.get_latest_events(limit=10)
        
        assert len(result) >= 3
        # Should be sorted by date descending
        dates = [e.date for e in result]
        assert dates == sorted(dates, reverse=True)
    
    async def test_get_latest_events_with_limit(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting latest events with limit."""
        repository = EventRepository(db_session)
        
        for i in range(10):
            await event_factory.create(
                db_session,
                date=datetime.utcnow() - timedelta(hours=i),
            )
        
        result = await repository.get_latest_events(limit=5)
        
        assert len(result) <= 5


@pytest.mark.integration
@pytest.mark.database
class TestEventRepositoryGoldsteinQueries:
    """Test Goldstein scale queries."""
    
    async def test_get_by_goldstein_range(
        self,
        db_session: AsyncSession,
        event_factory: type,
    ) -> None:
        """Test getting events by Goldstein scale range."""
        repository = EventRepository(db_session)
        
        await event_factory.create(db_session, goldstein_scale=3.0)
        await event_factory.create(db_session, goldstein_scale=-3.0)
        
        result = await repository.get_by_goldstein_range(0.0, 5.0)
        
        for event in result:
            assert 0.0 <= event.goldstein_scale <= 5.0
    
    async def test_get_by_goldstein_range_empty(
        self,
        db_session: AsyncSession,
        sample_events: list[Event],
    ) -> None:
        """Test Goldstein range with no matches."""
        repository = EventRepository(db_session)
        
        result = await repository.get_by_goldstein_range(-10.0, -9.0)
        
        assert len(result) == 0
