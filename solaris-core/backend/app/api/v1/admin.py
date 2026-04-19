"""Admin API endpoints for system diagnostics and management."""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_cache_service, get_db_session
from app.clients.bigquery_client import BigQueryClient
from app.clients.redis_client import RedisClient
from app.config import settings
from app.models.database.session import engine
from app.services.cache_service import CacheService

logger = structlog.get_logger()
router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/health/detailed",
    summary="Detailed health check",
    description="Returns detailed health status of all system components.",
)
async def detailed_health_check(
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
) -> dict[str, Any]:
    """Get detailed health status of all system components.
    
    Args:
        db: Database session.
        cache: Cache service.
        
    Returns:
        Health status for each component.
    """
    health_status = {
        "status": "healthy",
        "components": {},
    }
    
    # Check PostgreSQL
    try:
        result = await db.execute(text("SELECT version()"))
        version = result.scalar()
        
        # Get event count
        result = await db.execute(text("SELECT COUNT(*) FROM events"))
        event_count = result.scalar()
        
        health_status["components"]["postgresql"] = {
            "status": "healthy",
            "version": version[:50] if version else None,
            "event_count": event_count,
        }
    except Exception as e:
        logger.error("postgresql_health_check_failed", error=str(e))
        health_status["components"]["postgresql"] = {
            "status": "unhealthy",
            "error": str(e),
        }
        health_status["status"] = "degraded"
    
    # Check Redis
    try:
        # Test cache write/read
        test_key = "health:check"
        test_value = {"timestamp": "2026-02-01T11:00:00Z"}
        await cache.set(test_key, test_value, ttl=60)
        retrieved = await cache.get(test_key)
        
        health_status["components"]["redis"] = {
            "status": "healthy",
            "read_write_ok": retrieved == test_value,
        }
    except Exception as e:
        logger.error("redis_health_check_failed", error=str(e))
        health_status["components"]["redis"] = {
            "status": "unhealthy",
            "error": str(e),
        }
        health_status["status"] = "degraded"
    
    # Check BigQuery (optional - may not be configured)
    try:
        bq_client = BigQueryClient()
        await bq_client.connect()
        
        # Try a minimal query
        events = await bq_client.fetch_recent_events(hours=1, limit=1)
        
        await bq_client.disconnect()
        
        health_status["components"]["bigquery"] = {
            "status": "healthy",
            "sample_events_available": len(events) > 0,
        }
    except Exception as e:
        logger.warning("bigquery_health_check_failed", error=str(e))
        health_status["components"]["bigquery"] = {
            "status": "unconfigured_or_error",
            "error": str(e),
        }
    
    return health_status


@router.post(
    "/ingestion/trigger",
    summary="Trigger data ingestion",
    description="Manually trigger data ingestion from BigQuery to PostgreSQL.",
    responses={
        status.HTTP_200_OK: {"description": "Ingestion completed"},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Ingestion failed"},
    },
)
async def trigger_ingestion(
    hours: int = 24,
    db: AsyncSession = Depends(get_db_session),
    cache: CacheService = Depends(get_cache_service),
) -> dict[str, Any]:
    """Manually trigger data ingestion from BigQuery.
    
    Args:
        hours: Number of hours to look back for events.
        db: Database session.
        cache: Cache service.
        
    Returns:
        Ingestion statistics.
    """
    from app.clients.bigquery_client import BigQueryClient
    from app.services.event_service import EventService
    
    logger.info("manual_ingestion_triggered", hours=hours)
    
    try:
        bq_client = BigQueryClient()
        await bq_client.connect()
        
        service = EventService(
            db=db,
            cache=cache,
            bigquery=bq_client,
        )
        
        stats = await service.ingest_recent_events(hours=hours)
        
        await bq_client.disconnect()
        
        logger.info("manual_ingestion_completed", stats=stats)
        
        return {
            "status": "success",
            "ingestion_stats": stats,
        }
        
    except Exception as e:
        logger.error("manual_ingestion_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {str(e)}",
        )


@router.get(
    "/cache/stats",
    summary="Cache statistics",
    description="Get cache statistics and sample keys.",
)
async def get_cache_stats(
    cache: CacheService = Depends(get_cache_service),
) -> dict[str, Any]:
    """Get cache statistics.
    
    Args:
        cache: Cache service.
        
    Returns:
        Cache statistics.
    """
    try:
        # Access the underlying Redis client
        # This is a bit of a hack - in production we'd want a proper stats method
        stats = {
            "key_prefix": settings.cache.key_prefix,
            "default_ttl": settings.cache.default_ttl_seconds,
            "event_ttl": settings.cache.event_ttl_seconds,
        }
        
        return stats
        
    except Exception as e:
        logger.error("cache_stats_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get cache stats: {str(e)}",
        )


@router.get(
    "/database/stats",
    summary="Database statistics",
    description="Get database table statistics.",
)
async def get_database_stats(
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Get database statistics.
    
    Args:
        db: Database session.
        
    Returns:
        Database statistics.
    """
    try:
        # Get event count
        result = await db.execute(text("SELECT COUNT(*) FROM events"))
        event_count = result.scalar()
        
        # Get latest event date
        result = await db.execute(text("""
            SELECT MAX(datetime_added) FROM events
        """))
        latest_event = result.scalar()
        
        # Get earliest event date
        result = await db.execute(text("""
            SELECT MIN(datetime_added) FROM events
        """))
        earliest_event = result.scalar()
        
        # Get events by country (top 10)
        result = await db.execute(text("""
            SELECT action_geo_country_code, COUNT(*) as count
            FROM events
            WHERE action_geo_country_code IS NOT NULL
            GROUP BY action_geo_country_code
            ORDER BY count DESC
            LIMIT 10
        """))
        top_countries = [
            {"country": row[0], "count": row[1]}
            for row in result.fetchall()
        ]
        
        return {
            "event_count": event_count,
            "latest_event": latest_event.isoformat() if latest_event else None,
            "earliest_event": earliest_event.isoformat() if earliest_event else None,
            "top_countries": top_countries,
        }
        
    except Exception as e:
        logger.error("database_stats_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database stats: {str(e)}",
        )
