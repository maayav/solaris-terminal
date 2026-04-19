"""Test configuration and fixtures for Solaris backend tests."""

import asyncio
import logging
import os
from collections.abc import AsyncGenerator, Generator
from datetime import datetime, timedelta, timezone
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from faker import Faker
from fastapi import FastAPI
from geoalchemy2.elements import WKTElement
from httpx import ASGITransport, AsyncClient

# Set up logging for test configuration
logger = logging.getLogger(__name__)
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# Set test environment variables before importing app modules
os.environ["ENVIRONMENT"] = "test"

# Use Docker service names when running in Docker, fallback to localhost for local dev
_db_host = os.environ.get("TEST_DB_HOST", "db")  # 'db' is the Docker service name
_redis_host = os.environ.get("TEST_REDIS_HOST", "redis")  # 'redis' is the Docker service name

os.environ["DB_URL"] = os.environ.get(
    "TEST_DB_URL",
    f"postgresql+asyncpg://postgres:postgres@{_db_host}:5432/solaris_test",
)
os.environ["REDIS_URL"] = os.environ.get(
    "TEST_REDIS_URL",
    f"redis://{_redis_host}:6379/15",  # Use DB 15 for tests
)
os.environ["CACHE_KEY_PREFIX"] = "solaris:test:"
os.environ["LOG_LEVEL"] = "WARNING"

from app.config import settings
from app.main import create_application
from app.models.database.base import Base
from app.models.database.event import Event
from app.models.database.session import get_db_session
from app.models.schemas.event import EventFilterParams

# Initialize Faker for generating test data
fake = Faker()


# =============================================================================
# Database Fixtures
# =============================================================================


@pytest.fixture(scope="function")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create a fresh event loop for each test function.
    
    This ensures proper isolation and prevents 'another operation is in progress'
    errors with asyncpg connections.
    """
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> AsyncGenerator[Any, None]:
    """Create a test database engine for each test function.
    
    Function-scoped to align with event_loop scope and prevent
    asyncpg connection issues across different event loops.
    """
    # First, try to connect to default postgres db to create test db
    admin_db_url = str(settings.db.url).replace("/solaris_test", "/postgres")
    admin_engine = create_async_engine(admin_db_url, echo=False, isolation_level="AUTOCOMMIT")
    
    try:
        # Create test database if it doesn't exist (PostgreSQL doesn't support IF NOT EXISTS for CREATE DATABASE)
        # So we check pg_database first to avoid error spam in logs
        async with admin_engine.connect() as conn:
            result = await conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = 'solaris_test'")
            )
            exists = result.scalar()
            if not exists:
                # Need to commit/close the transaction before creating database
                await conn.execute(text("COMMIT"))
                await conn.execute(text("CREATE DATABASE solaris_test"))
                logger.info("test_database_created")
            else:
                logger.debug("test_database_already_exists")
    except Exception as e:
        logger.warning("test_database_setup_warning", error=str(e))
        # Continue anyway - database likely exists
    finally:
        await admin_engine.dispose()
    
    # Now create the actual test engine
    engine = create_async_engine(
        str(settings.db.url),
        echo=False,
        future=True,
    )
    
    # Enable PostGIS extension before creating tables
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Cleanup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine: Any) -> AsyncGenerator[AsyncSession, None]:
    """Create a fresh database session for each test.
    
    Uses a transaction that is rolled back after each test for isolation.
    """
    connection = await test_engine.connect()
    transaction = await connection.begin()
    
    # Bind the session to this specific connection
    async_session = async_sessionmaker(
        bind=connection,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with async_session() as session:
        yield session
    
    # Rollback ensures clean state for next test
    await transaction.rollback()
    await connection.close()


@pytest_asyncio.fixture
async def db_session_with_cleanup(db_session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    """Database session that cleans up created records after test."""
    created_records: list[Any] = []
    
    # Store reference to original add
    original_add = db_session.add
    
    def tracking_add(instance: Any) -> None:
        created_records.append(instance)
        original_add(instance)
    
    db_session.add = tracking_add  # type: ignore[method-assign]
    
    yield db_session
    
    # Cleanup created records
    for record in reversed(created_records):
        try:
            await db_session.delete(record)
        except Exception:
            pass  # Record may already be deleted
    
    await db_session.commit()


# =============================================================================
# Redis Fixtures
# =============================================================================


@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator[AsyncMock, None]:
    """Create a mock Redis client for testing."""
    mock_redis = AsyncMock()
    mock_redis.get = AsyncMock(return_value=None)
    mock_redis.set = AsyncMock(return_value=True)
    mock_redis.setex = AsyncMock(return_value=True)
    mock_redis.delete = AsyncMock(return_value=1)
    mock_redis.mget = AsyncMock(return_value=[])
    mock_redis.ping = AsyncMock(return_value=True)
    mock_redis.pipeline = MagicMock(return_value=AsyncMock())
    
    yield mock_redis


@pytest_asyncio.fixture
async def mock_cache_backend() -> AsyncGenerator[AsyncMock, None]:
    """Create a mock cache backend."""
    backend = AsyncMock()
    backend.get = AsyncMock(return_value=None)
    backend.set = AsyncMock(return_value=True)
    backend.delete = AsyncMock(return_value=True)
    backend.get_multi = AsyncMock(return_value={})
    backend.set_multi = AsyncMock(return_value=True)
    
    yield backend


# =============================================================================
# Application Fixtures
# =============================================================================


@pytest_asyncio.fixture
async def app(test_engine: Any) -> AsyncGenerator[FastAPI, None]:
    """Create a test FastAPI application."""
    app = create_application()
    
    # Override database dependency
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async_session = async_sessionmaker(
            test_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
        async with async_session() as session:
            yield session
            await session.rollback()
    
    app.dependency_overrides[get_db_session] = override_get_db
    
    # Mock Redis in app state
    mock_redis = AsyncMock()
    mock_redis.ping = AsyncMock(return_value=True)
    app.state.redis = mock_redis
    
    yield app
    
    # Clear overrides
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def async_client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP client for testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


# =============================================================================
# Event Factory Fixtures
# =============================================================================


class EventFactory:
    """Factory for creating Event test data."""
    
    _counter = 0
    
    @classmethod
    def _get_next_id(cls) -> int:
        """Get next unique event ID."""
        cls._counter += 1
        return 1000000 + cls._counter
    
    @classmethod
    def build(
        cls,
        **overrides: Any,
    ) -> dict[str, Any]:
        """Build event data dictionary."""
        event_id = overrides.get("id", cls._get_next_id())
        
        # Get lat/lon for geometry creation
        lat = overrides.get("action_geo_lat", 38.9072)
        lon = overrides.get("action_geo_lon", -77.0369)
        
        # Create geometry from lat/lon if not explicitly provided
        geom = overrides.get("geom")
        if geom is None and lat is not None and lon is not None:
            # Create WKT POINT geometry with SRID 4326
            geom = WKTElement(f"POINT({lon} {lat})", srid=4326)
        
        data = {
            "id": event_id,
            "date": overrides.get("date", datetime.now(timezone.utc)),
            "datetime_added": overrides.get("datetime_added", datetime.now(timezone.utc)),
            "source_url": overrides.get("source_url", fake.url()),
            "source_name": overrides.get("source_name", fake.domain_name()),
            "actor1_code": overrides.get("actor1_code", "USA"),
            "actor1_name": overrides.get("actor1_name", "United States"),
            "actor1_country_code": overrides.get("actor1_country_code", "USA"),
            "actor2_code": overrides.get("actor2_code", "CHN"),
            "actor2_name": overrides.get("actor2_name", "China"),
            "actor2_country_code": overrides.get("actor2_country_code", "CHN"),
            "event_code": overrides.get("event_code", "010"),
            "event_base_code": overrides.get("event_base_code", "01"),
            "event_root_code": overrides.get("event_root_code", "0"),
            "quad_class": overrides.get("quad_class", 1),
            "goldstein_scale": overrides.get("goldstein_scale", 3.0),
            "num_mentions": overrides.get("num_mentions", fake.random_int(1, 100)),
            "num_sources": overrides.get("num_sources", fake.random_int(1, 10)),
            "num_articles": overrides.get("num_articles", fake.random_int(1, 50)),
            "avg_tone": overrides.get("avg_tone", fake.random.uniform(-10, 10)),
            "action_geo_type": overrides.get("action_geo_type", 3),
            "action_geo_full_name": overrides.get("action_geo_full_name", "Washington, DC, United States"),
            "action_geo_country_code": overrides.get("action_geo_country_code", "US"),
            "action_geo_adm1_code": overrides.get("action_geo_adm1_code", "USDC"),
            "action_geo_lat": lat,
            "action_geo_lon": lon,
            "action_geo_feature_id": overrides.get("action_geo_feature_id", "12345"),
            "geom": geom,
        }
        
        # Apply any overrides (except geom which we already handled)
        for key, value in overrides.items():
            if key != "geom":
                data[key] = value
        return data
    
    @classmethod
    async def create(
        cls,
        session: AsyncSession,
        **overrides: Any,
    ) -> Event:
        """Create and persist an Event in the database."""
        data = cls.build(**overrides)
        event = Event(**data)
        session.add(event)
        await session.flush()
        await session.refresh(event)
        return event
    
    @classmethod
    async def create_batch(
        cls,
        session: AsyncSession,
        count: int,
        **overrides: Any,
    ) -> list[Event]:
        """Create multiple events."""
        events = []
        for i in range(count):
            event_overrides = overrides.copy()
            # Vary some fields for each event (use timezone-aware datetime)
            if "date" not in event_overrides:
                event_overrides["date"] = datetime.now(timezone.utc) - timedelta(hours=i)
            if "action_geo_lat" not in event_overrides:
                event_overrides["action_geo_lat"] = 38.9072 + (i * 0.1)
            if "action_geo_lon" not in event_overrides:
                event_overrides["action_geo_lon"] = -77.0369 + (i * 0.1)
            
            event = await cls.create(session, **event_overrides)
            events.append(event)
        
        return events


@pytest.fixture
def event_factory() -> type[EventFactory]:
    """Provide the EventFactory class."""
    return EventFactory


@pytest_asyncio.fixture
async def sample_event(db_session: AsyncSession) -> Event:
    """Create a single sample event."""
    return await EventFactory.create(db_session)


@pytest_asyncio.fixture
async def sample_events(db_session: AsyncSession) -> list[Event]:
    """Create a batch of sample events."""
    return await EventFactory.create_batch(db_session, count=10)


# =============================================================================
# Filter Fixtures
# =============================================================================


@pytest.fixture
def event_filter_params() -> EventFilterParams:
    """Create default event filter parameters."""
    return EventFilterParams(
        page=1,
        page_size=50,
        sort_by="date",
        sort_order="desc",
    )


@pytest.fixture
def bbox_filter_params() -> EventFilterParams:
    """Create event filter parameters with bounding box."""
    return EventFilterParams(
        page=1,
        page_size=50,
        sort_by="date",
        sort_order="desc",
        min_lat=38.0,
        max_lat=39.0,
        min_lon=-78.0,
        max_lon=-76.0,
    )


# =============================================================================
# Test Data Fixtures
# =============================================================================


@pytest.fixture
def sample_event_data() -> dict[str, Any]:
    """Provide sample event data for testing."""
    return {
        "id": 1234567890,
        "date": datetime.utcnow().isoformat(),
        "datetime_added": datetime.utcnow().isoformat(),
        "event_code": "010",
        "event_base_code": "01",
        "event_root_code": "0",
        "quad_class": 1,
        "goldstein_scale": 3.0,
        "num_mentions": 10,
        "num_sources": 3,
        "num_articles": 5,
        "avg_tone": 2.5,
        "actor1": {
            "code": "USA",
            "name": "United States",
            "country_code": "USA",
        },
        "actor2": {
            "code": "CHN",
            "name": "China",
            "country_code": "CHN",
        },
        "location": {
            "full_name": "Washington, DC, United States",
            "country_code": "US",
            "adm1_code": "USDC",
            "lat": 38.9072,
            "lon": -77.0369,
            "geo_type": 3,
        },
        "source_url": "https://example.com/news/article",
        "source_name": "example.com",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }


@pytest.fixture
def sample_event_list_response() -> dict[str, Any]:
    """Provide sample event list response."""
    return {
        "items": [
            {
                "id": 1234567890,
                "date": datetime.utcnow().isoformat(),
                "event_code": "010",
                "goldstein_scale": 3.0,
                "num_mentions": 10,
                "num_sources": 3,
                "num_articles": 5,
                "avg_tone": 2.5,
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 50,
        "pages": 1,
    }
