"""Dependency injection providers for FastAPI."""

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.bigquery_client import BigQueryClient
from app.clients.redis_client import RedisClient
from app.models.database.session import get_db_session
from app.services.cache_service import CacheService, create_cache_service
from app.services.event_service import EventService
from app.services.market_data_service import MarketDataService
from app.services.macro_data_service import MacroDataService


async def get_redis_client(request: Request) -> RedisClient:
    """Get Redis client from application state.
    
    Args:
        request: FastAPI request object.
        
    Returns:
        Redis client instance.
    """
    return request.app.state.redis


async def get_cache_service(
    redis: RedisClient = Depends(get_redis_client),
) -> CacheService:
    """Get cache service with Redis backend.
    
    Args:
        redis: Redis client dependency.
        
    Returns:
        Cache service instance.
    """
    return create_cache_service(redis)


async def get_bigquery_client() -> BigQueryClient:
    """Get BigQuery client singleton.
    
    Returns:
        BigQuery client instance.
    """
    client = BigQueryClient()
    await client.connect()
    return client


async def get_event_service(
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
) -> EventService:
    """Get EventService with all dependencies injected.
    
    Args:
        db: Database session dependency.
        cache: Cache service dependency.
        
    Returns:
        Configured EventService instance.
    """
    # BigQuery client is optional for read-only operations
    bigquery = None
    
    return EventService(
        db=db,
        cache=cache,
        bigquery=bigquery,
    )


async def get_event_service_with_ingestion(
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
    bigquery: BigQueryClient = Depends(get_bigquery_client),
) -> EventService:
    """Get EventService with BigQuery for ingestion operations.
    
    Args:
        db: Database session dependency.
        cache: Cache service dependency.
        bigquery: BigQuery client dependency.
        
    Returns:
        Configured EventService instance with BigQuery.
    """
    return EventService(
        db=db,
        cache=cache,
        bigquery=bigquery,
    )


async def get_market_data_service(
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
) -> MarketDataService:
    """Get MarketDataService with all dependencies injected.
    
    Args:
        db: Database session dependency.
        cache: Cache service dependency.
        
    Returns:
        Configured MarketDataService instance.
    """
    return MarketDataService(
        db=db,
        cache=cache,
    )


async def get_macro_data_service(
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
) -> MacroDataService:
    """Get MacroDataService with all dependencies injected.
    
    Args:
        db: Database session dependency.
        cache: Cache service dependency.
        
    Returns:
        Configured MacroDataService instance.
    """
    return MacroDataService(
        db=db,
        cache=cache,
    )
