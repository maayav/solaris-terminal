"""Diagnostic script to verify data flow from GDELT to PostgreSQL/Redis."""

import asyncio
import os
import sys

# Set environment for local testing
os.environ["ENVIRONMENT"] = "development"
os.environ["DB_URL"] = "postgresql+asyncpg://postgres:postgres@localhost:5432/solaris"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.clients.bigquery_client import BigQueryClient
from app.clients.redis_client import RedisClient
from app.config import settings
from app.models.database.session import get_db_context
from app.repositories.event import EventRepository
from app.services.cache_service import CacheService
from app.services.event_service import EventService

import structlog

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.dev.ConsoleRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


async def test_postgres_connection():
    """Test PostgreSQL connectivity and basic operations."""
    logger.info("=" * 60)
    logger.info("TEST 1: PostgreSQL Connection")
    logger.info("=" * 60)
    
    try:
        # Test direct connection
        engine = create_async_engine(
            str(settings.db.url),
            echo=False,
            future=True,
        )
        
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            logger.info("postgres_connected", version=version[:50])
        
        # Test table existence
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result.fetchall()]
            logger.info("postgres_tables_found", tables=tables)
        
        # Test event count
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT COUNT(*) FROM events"))
            count = result.scalar()
            logger.info("postgres_event_count", count=count)
        
        await engine.dispose()
        logger.info("postgres_test_passed")
        return True
        
    except Exception as e:
        logger.error("postgres_test_failed", error=str(e))
        return False


async def test_redis_connection():
    """Test Redis connectivity and basic operations."""
    logger.info("=" * 60)
    logger.info("TEST 2: Redis Connection")
    logger.info("=" * 60)
    
    try:
        redis_client = RedisClient()
        await redis_client.connect()
        
        # Test basic operations
        test_key = "test:debug:connection"
        test_value = {"status": "ok", "timestamp": "2026-02-01T11:00:00Z"}
        
        await redis_client.set(test_key, test_value, ttl=60)
        retrieved = await redis_client.get(test_key)
        
        if retrieved == test_value:
            logger.info("redis_read_write_ok")
        else:
            logger.error("redis_read_write_mismatch", expected=test_value, got=retrieved)
        
        # Check existing cache keys
        # Note: This requires direct redis client access
        if redis_client._client:
            keys = await redis_client._client.keys("solaris:*")
            logger.info("redis_existing_keys", count=len(keys), sample=keys[:5] if keys else [])
        
        await redis_client.disconnect()
        logger.info("redis_test_passed")
        return True
        
    except Exception as e:
        logger.error("redis_test_failed", error=str(e))
        return False


async def test_bigquery_connection():
    """Test BigQuery/GDELT connectivity."""
    logger.info("=" * 60)
    logger.info("TEST 3: BigQuery/GDELT Connection")
    logger.info("=" * 60)
    
    try:
        bq_client = BigQueryClient()
        await bq_client.connect()
        
        # Try to fetch a small sample of recent events
        logger.info("bigquery_fetching_sample...")
        events = await bq_client.fetch_recent_events(hours=1, limit=5)
        
        logger.info("bigquery_events_fetched", count=len(events))
        
        if events:
            sample = events[0]
            logger.info("bigquery_sample_event", 
                       event_id=sample.get("id"),
                       date=sample.get("date"),
                       actor1=sample.get("actor1_name"),
                       actor2=sample.get("actor2_name"))
        
        await bq_client.disconnect()
        logger.info("bigquery_test_passed")
        return True, events
        
    except Exception as e:
        logger.error("bigquery_test_failed", error=str(e))
        return False, []


async def test_event_service():
    """Test EventService with database and cache."""
    logger.info("=" * 60)
    logger.info("TEST 4: EventService Integration")
    logger.info("=" * 60)
    
    try:
        async with get_db_context() as db:
            # Create cache service
            redis_client = RedisClient()
            await redis_client.connect()
            cache = CacheService(redis_client)
            
            # Create event service (without BigQuery for read test)
            service = EventService(db=db, cache=cache, bigquery=None)
            
            # Test getting latest events
            from app.models.schemas.event import EventFilterParams
            
            filters = EventFilterParams(page=1, page_size=10)
            logger.info("event_service_querying...")
            
            result = await service.get_events(filters)
            logger.info("event_service_result", 
                       total=result.total,
                       items_count=len(result.items),
                       pages=result.pages)
            
            await redis_client.disconnect()
            logger.info("event_service_test_passed")
            return True
            
    except Exception as e:
        logger.error("event_service_test_failed", error=str(e))
        import traceback
        logger.error("traceback", trace=traceback.format_exc())
        return False


async def test_data_ingestion():
    """Test the data ingestion flow from BigQuery to PostgreSQL."""
    logger.info("=" * 60)
    logger.info("TEST 5: Data Ingestion Flow")
    logger.info("=" * 60)
    
    try:
        async with get_db_context() as db:
            # Create dependencies
            redis_client = RedisClient()
            await redis_client.connect()
            cache = CacheService(redis_client)
            
            bq_client = BigQueryClient()
            await bq_client.connect()
            
            # Create event service with BigQuery
            service = EventService(db=db, cache=cache, bigquery=bq_client)
            
            # Get initial count
            from app.models.schemas.event import EventFilterParams
            initial_result = await service.get_events(EventFilterParams(page=1, page_size=1))
            initial_count = initial_result.total
            logger.info("ingestion_initial_count", count=initial_count)
            
            # Try to ingest recent events (last 1 hour for test)
            logger.info("ingestion_starting...")
            stats = await service.ingest_recent_events(hours=1)
            logger.info("ingestion_completed", stats=stats)
            
            # Get final count
            final_result = await service.get_events(EventFilterParams(page=1, page_size=1))
            final_count = final_result.total
            logger.info("ingestion_final_count", count=final_count)
            
            await bq_client.disconnect()
            await redis_client.disconnect()
            
            logger.info("data_ingestion_test_passed")
            return True
            
    except Exception as e:
        logger.error("data_ingestion_test_failed", error=str(e))
        import traceback
        logger.error("traceback", trace=traceback.format_exc())
        return False


async def main():
    """Run all diagnostic tests."""
    logger.info("\n" + "=" * 60)
    logger.info("SOLARIS DATA FLOW DIAGNOSTICS")
    logger.info("=" * 60)
    logger.info("configuration", 
               db_url=str(settings.db.url).replace("postgres:postgres", "***:***"),
               redis_url=str(settings.redis.url),
               bq_project=settings.bigquery.project_id)
    
    results = {}
    
    # Run tests
    results["postgres"] = await test_postgres_connection()
    results["redis"] = await test_redis_connection()
    results["bigquery"], events = await test_bigquery_connection()
    results["event_service"] = await test_event_service()
    results["data_ingestion"] = await test_data_ingestion()
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("DIAGNOSTIC SUMMARY")
    logger.info("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        logger.info("\n🎉 All tests passed! Data flow is working correctly.")
    else:
        logger.info("\n⚠️ Some tests failed. Check logs above for details.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
