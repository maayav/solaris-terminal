# Solaris Terminal - Backend Architecture

## Overview

This document defines the improved, scalable backend architecture for Solaris Terminal. The architecture follows clean architecture principles with clear separation of concerns, making it easy to extend, test, and maintain.

## Architecture Philosophy

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ARCHITECTURE LAYERS                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         PRESENTATION LAYER                           │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │   API Routes │  │  Middleware  │  │   Dependency Injection   │   │    │
│  │  │   (FastAPI)  │  │  (Auth, CORS)│  │       (FastAPI deps)     │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    ▲                                         │
│                                    │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                          SERVICE LAYER                               │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │Event Service │  │Market Service│  │    Macro Service         │   │    │
│  │  │              │  │              │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │Cache Service │  │Ticker Mapping│  │    Scheduler Service     │   │    │
│  │  │              │  │    Service   │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    ▲                                         │
│                                    │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         REPOSITORY LAYER                             │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │Event Repository│ │Quote Repository│ │  Macro Repository       │   │    │
│  │  │              │  │              │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  │  ┌──────────────┐  ┌──────────────┐                                  │    │
│  │  │Cache Repository│ │Price Repository│                                │    │
│  │  │              │  │              │                                  │    │
│  │  └──────────────┘  └──────────────┘                                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    ▲                                         │
│                                    │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         CLIENT LAYER                                 │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │BigQuery Client│ │Finnhub Client│  │  Alpha Vantage Client    │   │    │
│  │  │              │  │              │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  │  ┌──────────────┐  ┌──────────────┐                                  │    │
│  │  │ FRED Client  │  │ Redis Client │                                  │    │
│  │  │              │  │              │                                  │    │
│  │  └──────────────┘  └──────────────┘                                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    ▲                                         │
│                                    │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         INFRASTRUCTURE LAYER                         │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │  PostgreSQL  │  │    Redis     │  │    BigQuery (GDELT)      │   │    │
│  │  │   + PostGIS  │  │   (Cache)    │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │    │
│  │  │   Finnhub    │  │Alpha Vantage │  │    FRED API              │   │    │
│  │  │     API      │  │     API      │  │                          │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Key Design Principles

### 1. Dependency Inversion
Services depend on abstractions (interfaces/protocols), not concrete implementations. This allows easy swapping of data sources and testing with mocks.

### 2. Single Responsibility
Each module has one reason to change:
- **Clients**: Handle external API communication
- **Repositories**: Handle data persistence
- **Services**: Contain business logic
- **API Routes**: Handle HTTP concerns only

### 3. Circuit Breaker Pattern
External API calls use circuit breakers to prevent cascading failures when services are down.

### 4. Rate Limiting
Each external client manages its own rate limiting to respect free-tier constraints.

### 5. Caching Strategy
Multi-level caching:
- **Redis**: Short-term API response caching (1-5 minutes)
- **PostgreSQL**: Long-term data storage (events, prices)
- **In-memory**: Application-level caching for hot data

## Project Structure

```
solaris-core/backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration management
│   │
│   ├── api/                       # Presentation layer
│   │   ├── __init__.py
│   │   ├── deps.py                # FastAPI dependencies
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py          # API v1 router aggregator
│   │   │   ├── events.py          # Event endpoints
│   │   │   ├── market.py          # Market data endpoints
│   │   │   └── macro.py           # Macro indicators endpoints
│   │   └── middleware/
│   │       ├── __init__.py
│   │       ├── error_handler.py   # Global error handling
│   │       ├── rate_limiter.py    # Rate limiting middleware
│   │       └── cors.py            # CORS configuration
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── base.py                # Base service class
│   │   ├── events.py              # Event service
│   │   ├── market.py              # Market data service
│   │   ├── macro.py               # Macro indicators service
│   │   ├── ticker_mapping.py      # Event-to-ticker mapping service
│   │   ├── cache.py               # Cache management service
│   │   └── scheduler.py           # Background job scheduler
│   │
│   ├── repositories/              # Data access layer
│   │   ├── __init__.py
│   │   ├── base.py                # Base repository class
│   │   ├── events.py              # Event repository
│   │   ├── quotes.py              # Stock quote repository
│   │   ├── prices.py              # Historical price repository
│   │   ├── macro.py               # Macro indicator repository
│   │   └── cache.py               # Cache repository
│   │
│   ├── clients/                   # External API clients
│   │   ├── __init__.py
│   │   ├── base.py                # Base client with circuit breaker
│   │   ├── bigquery.py            # GDELT BigQuery client
│   │   ├── finnhub.py             # Finnhub API client
│   │   ├── alpha_vantage.py       # Alpha Vantage API client
│   │   ├── fred.py                # FRED API client
│   │   └── redis.py               # Redis client wrapper
│   │
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   ├── domain/                # Domain entities
│   │   │   ├── __init__.py
│   │   │   ├── events.py          # Event domain model
│   │   │   ├── market.py          # Market data domain model
│   │   │   └── macro.py           # Macro indicator domain model
│   │   ├── schemas/               # Pydantic schemas (API)
│   │   │   ├── __init__.py
│   │   │   ├── events.py          # Event request/response schemas
│   │   │   ├── market.py          # Market data schemas
│   │   │   └── macro.py           # Macro indicator schemas
│   │   └── database/              # SQLAlchemy models
│   │       ├── __init__.py
│   │       ├── base.py            # Base SQLAlchemy model
│   │       ├── events.py          # Event ORM model
│   │       ├── quotes.py          # Quote ORM model
│   │       ├── prices.py          # Price ORM model
│   │       └── macro.py           # Macro ORM model
│   │
│   ├── core/                      # Core utilities
│   │   ├── __init__.py
│   │   ├── exceptions.py          # Custom exceptions
│   │   ├── logging.py             # Logging configuration
│   │   ├── security.py            # Security utilities
│   │   └── constants.py           # Application constants
│   │
│   └── tasks/                     # Background tasks
│       ├── __init__.py
│       ├── events.py              # Event ingestion tasks
│       ├── market.py              # Market data sync tasks
│       └── macro.py               # Macro data sync tasks
│
├── alembic/                       # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── conftest.py                # Pytest fixtures
│   ├── unit/                      # Unit tests
│   │   ├── test_services/
│   │   ├── test_repositories/
│   │   └── test_clients/
│   ├── integration/               # Integration tests
│   │   ├── test_api/
│   │   └── test_database/
│   └── e2e/                       # End-to-end tests
│
├── scripts/                       # Utility scripts
│   ├── init_db.py
│   └── seed_data.py
│
├── docker/                        # Docker configurations
│   ├── Dockerfile
│   ├── Dockerfile.dev
│   └── entrypoint.sh
│
├── docs/                          # Additional documentation
│   ├── api.md
│   └── deployment.md
│
├── pyproject.toml                 # Python dependencies
├── poetry.lock                    # Locked dependencies
├── docker-compose.yml             # Local development
├── docker-compose.prod.yml        # Production deployment
├── .env.example                   # Environment template
├── .env                           # Local environment (gitignored)
└── README.md                      # Project documentation
```

## Data Flow

### Event Ingestion Flow

```mermaid
sequenceDiagram
    participant Scheduler
    participant EventService
    participant BigQueryClient
    participant EventRepository
    participant PostgreSQL

    Scheduler->>EventService: ingest_recent_events()
    EventService->>BigQueryClient: query_events(since=15min_ago)
    BigQueryClient-->>EventService: raw_events[]
    EventService->>EventService: transform_to_domain(raw_events)
    EventService->>EventRepository: bulk_upsert(events)
    EventRepository->>PostgreSQL: INSERT/UPDATE events
    PostgreSQL-->>EventRepository: success
    EventRepository-->>EventService: saved_count
    EventService-->>Scheduler: ingestion_complete
```

### API Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant APIRouter
    participant EventService
    participant CacheService
    participant EventRepository
    participant PostgreSQL

    Client->>APIRouter: GET /api/v1/events?region=EMEA
    APIRouter->>EventService: get_events(filters)
    EventService->>CacheService: get(cache_key)
    alt Cache Hit
        CacheService-->>EventService: cached_events
    else Cache Miss
        EventService->>EventRepository: get_by_filters(filters)
        EventRepository->>PostgreSQL: SELECT * FROM events
        PostgreSQL-->>EventRepository: events[]
        EventRepository-->>EventService: events[]
        EventService->>CacheService: set(cache_key, events, ttl=60)
    end
    EventService-->>APIRouter: events[]
    APIRouter-->>Client: JSON response
```

### Market Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant MarketService
    participant CacheService
    participant QuoteRepository
    participant FinnhubClient

    Client->>MarketService: get_quotes(symbols)
    MarketService->>CacheService: get_multi(symbols)
    CacheService-->>MarketService: cached_quotes
    MarketService->>MarketService: identify_missing(symbols, cached)
    alt Has Missing
        MarketService->>FinnhubClient: get_quotes(missing_symbols)
        FinnhubClient-->>MarketService: fresh_quotes
        MarketService->>QuoteRepository: upsert(fresh_quotes)
        MarketService->>CacheService: set_multi(fresh_quotes, ttl=60)
    end
    MarketService-->>Client: all_quotes
```

## Configuration Management

The application uses Pydantic Settings for type-safe configuration:

```python
# app/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Solaris Terminal API"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_DB: int = 0
    
    # BigQuery
    BIGQUERY_PROJECT_ID: str
    BIGQUERY_DATASET: str = "gdeltv2"
    BIGQUERY_TABLE: str = "events"
    
    # External APIs
    FINNHUB_API_KEY: str
    FINNHUB_BASE_URL: str = "https://finnhub.io/api/v1"
    FINNHUB_RATE_LIMIT: int = 60  # calls per minute
    
    ALPHA_VANTAGE_API_KEY: str
    ALPHA_VANTAGE_BASE_URL: str = "https://www.alphavantage.co/query"
    ALPHA_VANTAGE_RATE_LIMIT: int = 5  # calls per minute
    
    FRED_API_KEY: str
    FRED_BASE_URL: str = "https://api.stlouisfed.org/fred"
    FRED_RATE_LIMIT: int = 120  # calls per day
    
    # Caching
    CACHE_TTL_QUOTES: int = 60  # seconds
    CACHE_TTL_EVENTS: int = 300  # seconds
    CACHE_TTL_MACRO: int = 86400  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

## Error Handling Strategy

```python
# app/core/exceptions.py

class SolarisException(Exception):
    """Base exception for Solaris Terminal."""
    status_code: int = 500
    detail: str = "Internal server error"

class ExternalAPIError(SolarisException):
    """External API call failed."""
    status_code = 502
    detail = "External service unavailable"

class RateLimitExceeded(SolarisException):
    """API rate limit exceeded."""
    status_code = 429
    detail = "Rate limit exceeded"

class DataNotFound(SolarisException):
    """Requested data not found."""
    status_code = 404
    detail = "Data not found"

class ValidationError(SolarisException):
    """Input validation failed."""
    status_code = 422
    detail = "Validation error"
```

## Rate Limiting Implementation

Each external client implements token bucket rate limiting:

```python
# app/clients/base.py
import asyncio
from datetime import datetime, timedelta
from typing import Optional

class RateLimiter:
    def __init__(self, calls: int, period: int):
        self.calls = calls
        self.period = period
        self.tokens = calls
        self.last_update = datetime.utcnow()
        self._lock = asyncio.Lock()
    
    async def acquire(self) -> bool:
        async with self._lock:
            now = datetime.utcnow()
            elapsed = (now - self.last_update).total_seconds()
            
            # Replenish tokens
            tokens_to_add = int(elapsed / self.period * self.calls)
            self.tokens = min(self.calls, self.tokens + tokens_to_add)
            self.last_update = now
            
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False
    
    async def wait_for_token(self):
        while not await self.acquire():
            await asyncio.sleep(0.1)
```

## Circuit Breaker Pattern

```python
# app/clients/base.py
from enum import Enum
import asyncio

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if recovered

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
    
    async def call(self, func, *args, **kwargs):
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
            else:
                raise ExternalAPIError("Circuit breaker is open")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        if not self.last_failure_time:
            return True
        elapsed = (datetime.utcnow() - self.last_failure_time).total_seconds()
        return elapsed >= self.recovery_timeout
    
    def _on_success(self):
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
```

## Caching Strategy

Multi-level caching with Redis as primary cache:

```python
# app/services/cache.py
from typing import Optional, Any
import json
import pickle

class CacheService:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.serializer = pickle  # or json for human-readable
    
    async def get(self, key: str) -> Optional[Any]:
        data = await self.redis.get(key)
        if data:
            return self.serializer.loads(data)
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 300):
        serialized = self.serializer.dumps(value)
        await self.redis.setex(key, ttl, serialized)
    
    async def get_multi(self, keys: list[str]) -> dict[str, Any]:
        values = await self.redis.mget(keys)
        return {
            k: self.serializer.loads(v) 
            for k, v in zip(keys, values) 
            if v
        }
    
    async def set_multi(self, mapping: dict[str, Any], ttl: int = 300):
        pipe = self.redis.pipeline()
        for key, value in mapping.items():
            serialized = self.serializer.dumps(value)
            pipe.setex(key, ttl, serialized)
        await pipe.execute()
    
    def make_key(self, prefix: str, *parts) -> str:
        """Generate cache key: events:EMEA:2026-01-31"""
        return f"{prefix}:{':'.join(str(p) for p in parts)}"
```

## Background Job Scheduler

Using APScheduler for background tasks:

```python
# app/services/scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

class SchedulerService:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.jobs = {}
    
    def start(self):
        self.scheduler.start()
    
    def shutdown(self):
        self.scheduler.shutdown()
    
    def schedule_event_ingestion(self, interval_minutes: int = 15):
        """Schedule GDELT event ingestion every N minutes."""
        job = self.scheduler.add_job(
            func=self._ingest_events,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id="event_ingestion",
            replace_existing=True
        )
        self.jobs["event_ingestion"] = job
    
    def schedule_quote_refresh(self, interval_minutes: int = 1):
        """Schedule quote refresh for popular tickers."""
        job = self.scheduler.add_job(
            func=self._refresh_quotes,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id="quote_refresh",
            replace_existing=True
        )
        self.jobs["quote_refresh"] = job
    
    def schedule_macro_sync(self, interval_hours: int = 24):
        """Schedule daily macro indicator sync."""
        job = self.scheduler.add_job(
            func=self._sync_macro,
            trigger=IntervalTrigger(hours=interval_hours),
            id="macro_sync",
            replace_existing=True
        )
        self.jobs["macro_sync"] = job
    
    async def _ingest_events(self):
        # Implementation in tasks/events.py
        pass
    
    async def _refresh_quotes(self):
        # Implementation in tasks/market.py
        pass
    
    async def _sync_macro(self):
        # Implementation in tasks/macro.py
        pass
```

## Database Schema (SQLAlchemy Models)

```python
# app/models/database/events.py
from sqlalchemy import Column, BigInteger, String, DateTime, Date, Numeric, Integer, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geometry
from app.models.database.base import Base

class Event(Base):
    __tablename__ = "events"
    
    id = Column(BigInteger, primary_key=True)
    global_event_id = Column(BigInteger, unique=True, nullable=False, index=True)
    sql_date = Column(Date, nullable=False, index=True)
    event_datetime = Column(DateTime(timezone=True))
    
    # Actors
    actor1_name = Column(String(255), index=True)
    actor2_name = Column(String(255))
    actor1_country_code = Column(String(10))
    actor2_country_code = Column(String(10))
    
    # Event coding
    event_code = Column(String(10), index=True)
    event_base_code = Column(String(10))
    event_root_code = Column(String(10))
    
    # Metrics
    goldstein_scale = Column(Numeric(4, 2), index=True)
    num_mentions = Column(Integer)
    num_sources = Column(Integer)
    num_articles = Column(Integer)
    avg_tone = Column(Numeric(6, 4))
    
    # Geography
    actor1_geo_lat = Column(Numeric(10, 6))
    actor1_geo_lon = Column(Numeric(10, 6))
    actor1_geo_fullname = Column(String(500))
    action_geo_lat = Column(Numeric(10, 6))
    action_geo_lon = Column(Numeric(10, 6))
    action_geo_fullname = Column(String(500))
    geom = Column(Geometry("POINT", srid=4326))
    
    # Source
    source_url = Column(Text)
    date_added = Column(DateTime(timezone=True))
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default="now()")
    updated_at = Column(DateTime(timezone=True), server_default="now()", onupdate="now()")
    raw_data = Column(JSONB)
    
    __table_args__ = (
        Index("idx_events_geom", "geom", postgresql_using="GIST"),
        Index("idx_events_date_goldstein", "sql_date", "goldstein_scale"),
    )

# app/models/database/quotes.py
class StockQuote(Base):
    __tablename__ = "stock_quotes"
    
    symbol = Column(String(20), primary_key=True)
    current_price = Column(Numeric(12, 4))
    change = Column(Numeric(12, 4))
    change_percent = Column(Numeric(6, 2))
    high = Column(Numeric(12, 4))
    low = Column(Numeric(12, 4))
    open = Column(Numeric(12, 4))
    previous_close = Column(Numeric(12, 4))
    last_updated = Column(DateTime(timezone=True), server_default="now()")
    raw_data = Column(JSONB)

# app/models/database/prices.py
class StockPrice(Base):
    __tablename__ = "stock_prices"
    
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    open = Column(Numeric(12, 4))
    high = Column(Numeric(12, 4))
    low = Column(Numeric(12, 4))
    close = Column(Numeric(12, 4))
    volume = Column(BigInteger)
    
    __table_args__ = (
        Index("idx_prices_symbol_date", "symbol", "date", unique=True),
    )

# app/models/database/macro.py
class MacroIndicator(Base):
    __tablename__ = "macro_indicators"
    
    series_id = Column(String(50), primary_key=True)
    title = Column(String(255))
    last_value = Column(Numeric(15, 6))
    prev_value = Column(Numeric(15, 6))
    last_updated = Column(Date)
    frequency = Column(String(20))
    units = Column(String(50))
    raw_data = Column(JSONB)
```

## API Schema (Pydantic)

```python
# app/models/schemas/events.py
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal

class Location(BaseModel):
    name: str
    lat: Decimal
    lon: Decimal

class EventResponse(BaseModel):
    id: str
    global_event_id: int
    date: date
    datetime: Optional[datetime]
    actor1: Optional[str]
    actor2: Optional[str]
    event_code: str
    event_description: str
    goldstein_scale: Decimal
    num_mentions: int
    avg_tone: Decimal
    location: Location
    source_url: Optional[str]
    
    class Config:
        from_attributes = True

class EventListResponse(BaseModel):
    events: List[EventResponse]
    meta: dict

class EventFilterParams(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    region: Optional[str] = "global"
    min_goldstein: Optional[Decimal] = Field(default=-10, ge=-10, le=10)
    max_goldstein: Optional[Decimal] = Field(default=10, ge=-10, le=10)
    bbox: Optional[str] = None  # "lat1,lon1,lat2,lon2"
    limit: int = Field(default=1000, le=5000)
```

## Repository Pattern

```python
# app/repositories/base.py
from typing import Generic, TypeVar, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, session: AsyncSession, model: type[ModelType]):
        self.session = session
        self.model = model
    
    async def get_by_id(self, id: int) -> Optional[ModelType]:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[ModelType]:
        result = await self.session.execute(
            select(self.model).limit(limit).offset(offset)
        )
        return result.scalars().all()
    
    async def create(self, obj: ModelType) -> ModelType:
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj
    
    async def bulk_create(self, objs: List[ModelType]) -> int:
        self.session.add_all(objs)
        await self.session.commit()
        return len(objs)
    
    async def update(self, id: int, data: dict) -> Optional[ModelType]:
        await self.session.execute(
            update(self.model).where(self.model.id == id).values(**data)
        )
        await self.session.commit()
        return await self.get_by_id(id)
    
    async def delete(self, id: int) -> bool:
        result = await self.session.execute(
            delete(self.model).where(self.model.id == id)
        )
        await self.session.commit()
        return result.rowcount > 0
```

## Service Layer

```python
# app/services/events.py
from typing import List, Optional
from datetime import datetime, timedelta
from app.repositories.events import EventRepository
from app.clients.bigquery import BigQueryClient
from app.services.cache import CacheService
from app.models.domain.events import Event
from app.models.schemas.events import EventFilterParams, EventResponse

class EventService:
    def __init__(
        self,
        repository: EventRepository,
        bigquery: BigQueryClient,
        cache: CacheService
    ):
        self.repository = repository
        self.bigquery = bigquery
        self.cache = cache
    
    async def get_events(self, filters: EventFilterParams) -> List[EventResponse]:
        # Generate cache key from filters
        cache_key = self.cache.make_key("events", filters.json())
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        
        # Query database
        events = await self.repository.get_by_filters(
            start_date=filters.start_date,
            end_date=filters.end_date,
            region=filters.region,
            min_goldstein=filters.min_goldstein,
            max_goldstein=filters.max_goldstein,
            bbox=filters.bbox,
            limit=filters.limit
        )
        
        # Transform to response schema
        responses = [self._to_response(e) for e in events]
        
        # Cache results
        await self.cache.set(cache_key, responses, ttl=300)
        
        return responses
    
    async def ingest_recent_events(self, minutes: int = 15) -> int:
        """Ingest events from BigQuery that were added in the last N minutes."""
        since = datetime.utcnow() - timedelta(minutes=minutes)
        
        # Fetch from BigQuery
        raw_events = await self.bigquery.query_recent_events(since)
        
        # Transform to domain models
        events = [self._transform_event(e) for e in raw_events]
        
        # Bulk upsert to database
        count = await self.repository.bulk_upsert(events)
        
        return count
    
    def _to_response(self, event: Event) -> EventResponse:
        return EventResponse(
            id=str(event.id),
            global_event_id=event.global_event_id,
            date=event.sql_date,
            # ... mapping logic
        )
    
    def _transform_event(self, raw: dict) -> Event:
        # Transform BigQuery row to domain model
        pass
```

## API Routes

```python
# app/api/v1/events.py
from fastapi import APIRouter, Depends, Query
from typing import List, Optional
from datetime import date
from decimal import Decimal

from app.services.events import EventService
from app.models.schemas.events import EventResponse, EventListResponse, EventFilterParams
from app.api.deps import get_event_service

router = APIRouter(prefix="/events", tags=["events"])

@router.get("", response_model=EventListResponse)
async def list_events(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    region: str = "global",
    min_goldstein: Decimal = Query(default=-10, ge=-10, le=10),
    max_goldstein: Decimal = Query(default=10, ge=-10, le=10),
    bbox: Optional[str] = None,
    limit: int = Query(default=1000, le=5000),
    service: EventService = Depends(get_event_service)
):
    """Get events with optional filtering."""
    filters = EventFilterParams(
        start_date=start_date,
        end_date=end_date,
        region=region,
        min_goldstein=min_goldstein,
        max_goldstein=max_goldstein,
        bbox=bbox,
        limit=limit
    )
    
    events = await service.get_events(filters)
    
    return EventListResponse(
        events=events,
        meta={
            "total": len(events),
            "filters_applied": filters.dict()
        }
    )

@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    service: EventService = Depends(get_event_service)
):
    """Get a single event by ID."""
    event = await service.get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
```

## Dependency Injection

```python
# app/api/deps.py
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.database import get_async_session
from app.clients.bigquery import BigQueryClient
from app.clients.finnhub import FinnhubClient
from app.clients.redis import RedisClient
from app.repositories.events import EventRepository
from app.repositories.quotes import QuoteRepository
from app.services.events import EventService
from app.services.market import MarketService
from app.services.cache import CacheService

# Database session
async def get_db() -> AsyncSession:
    async with get_async_session() as session:
        yield session

# Clients
async def get_redis_client() -> RedisClient:
    return RedisClient(settings.REDIS_URL)

async def get_bigquery_client() -> BigQueryClient:
    return BigQueryClient(
        project_id=settings.BIGQUERY_PROJECT_ID,
        dataset=settings.BIGQUERY_DATASET
    )

async def get_finnhub_client() -> FinnhubClient:
    return FinnhubClient(
        api_key=settings.FINNHUB_API_KEY,
        rate_limit=settings.FINNHUB_RATE_LIMIT
    )

# Services with dependencies
async def get_cache_service(
    redis: RedisClient = Depends(get_redis_client)
) -> CacheService:
    return CacheService(redis)

async def get_event_service(
    db: AsyncSession = Depends(get_db),
    bigquery: BigQueryClient = Depends(get_bigquery_client),
    cache: CacheService = Depends(get_cache_service)
) -> EventService:
    repository = EventRepository(db)
    return EventService(repository, bigquery, cache)

async def get_market_service(
    db: AsyncSession = Depends(get_db),
    finnhub: FinnhubClient = Depends(get_finnhub_client),
    cache: CacheService = Depends(get_cache_service)
) -> MarketService:
    quote_repo = QuoteRepository(db)
    return MarketService(quote_repo, finnhub, cache)
```

## Testing Strategy

```python
# tests/conftest.py
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_async_session
from app.config import settings

# Test database
TEST_DATABASE_URL = "postgresql+asyncpg://test:test@localhost/test_solaris"

@pytest.fixture(scope="session")
def event_loop():
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def db_session():
    engine = create_async_engine(TEST_DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_async_session] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()

# tests/unit/test_services/test_events.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.events import EventService

@pytest.fixture
def event_service():
    repository = AsyncMock()
    bigquery = AsyncMock()
    cache = AsyncMock()
    return EventService(repository, bigquery, cache)

@pytest.mark.asyncio
async def test_get_events_cache_hit(event_service):
    # Arrange
    cached_events = [{"id": "1", "global_event_id": 123}]
    event_service.cache.get.return_value = cached_events
    
    # Act
    result = await event_service.get_events(mock_filters)
    
    # Assert
    assert result == cached_events
    event_service.repository.get_by_filters.assert_not_called()

@pytest.mark.asyncio
async def test_get_events_cache_miss(event_service):
    # Arrange
    event_service.cache.get.return_value = None
    db_events = [MagicMock(id=1, global_event_id=123)]
    event_service.repository.get_by_filters.return_value = db_events
    
    # Act
    result = await event_service.get_events(mock_filters)
    
    # Assert
    assert len(result) == 1
    event_service.cache.set.assert_called_once()
```

## Deployment Configuration

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/solaris
      - REDIS_URL=redis://redis:6379
      - BIGQUERY_PROJECT_ID=${BIGQUERY_PROJECT_ID}
      - FINNHUB_API_KEY=${FINNHUB_API_KEY}
      - ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY}
      - FRED_API_KEY=${FRED_API_KEY}
    depends_on:
      - db
      - redis
    volumes:
      - ./app:/app/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=solaris
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  scheduler:
    build:
      context: .
      dockerfile: docker/Dockerfile
    environment:
      - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/solaris
      - REDIS_URL=redis://redis:6379
      # ... other env vars
    depends_on:
      - db
      - redis
    command: python -m app.tasks.scheduler
    profiles:
      - scheduler

volumes:
  postgres_data:
```

## Environment Variables Template

```bash
# .env.example

# Application
DEBUG=false
ENVIRONMENT=development
LOG_LEVEL=info

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/solaris

# Redis
REDIS_URL=redis://localhost:6379/0

# BigQuery
BIGQUERY_PROJECT_ID=your-gcp-project
BIGQUERY_DATASET=gdeltv2
BIGQUERY_TABLE=events
BIGQUERY_SERVICE_ACCOUNT_KEY_PATH=/path/to/service-account.json

# External APIs
FINNHUB_API_KEY=your_finnhub_key
ALPHA_VANTAGE_API_KEY=your_av_key
FRED_API_KEY=your_fred_key

# Caching (seconds)
CACHE_TTL_QUOTES=60
CACHE_TTL_EVENTS=300
CACHE_TTL_MACRO=86400

# Rate Limiting
RATE_LIMIT_ENABLED=true
```

## Summary

This architecture provides:

1. **Clear Separation of Concerns**: Each layer has a single responsibility
2. **Testability**: Easy to mock dependencies and test in isolation
3. **Scalability**: Stateless services that can be horizontally scaled
4. **Resilience**: Circuit breakers and rate limiting prevent cascading failures
5. **Performance**: Multi-level caching reduces API calls and database queries
6. **Maintainability**: Clean code organization makes it easy to add features
7. **Observability**: Structured logging and error handling for debugging

The modular design allows you to:
- Swap BigQuery for another event source
- Add new external APIs with minimal changes
- Scale individual services independently
- Test components in isolation
