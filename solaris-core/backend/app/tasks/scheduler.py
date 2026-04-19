"""Solaris Terminal Task Scheduler Module.

This module handles scheduled background tasks including:
- GDELT event data ingestion from BigQuery
- Cache warming and cleanup
- Data aggregation and analytics
"""

import asyncio
import logging
from datetime import datetime, timedelta

from app.clients.bigquery_client import BigQueryClient
from app.clients.redis_client import RedisClient
from app.config import settings
from app.models.database.session import get_db_context
from app.services.cache_service import CacheService
from app.services.event_service import EventService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class TaskScheduler:
    """Background task scheduler for data ingestion and maintenance."""
    
    def __init__(self):
        """Initialize the scheduler."""
        self._running = False
        self._tasks = []
        self._redis_client: RedisClient | None = None
        self._bigquery_client: BigQueryClient | None = None
        
    async def start(self):
        """Start the scheduler and all background tasks."""
        logger.info("Starting Solaris Terminal scheduler...")
        self._running = True
        
        # Initialize connections
        await self._initialize_connections()
        
        # Start background tasks
        self._tasks = [
            asyncio.create_task(self._event_ingestion_loop()),
            asyncio.create_task(self._heartbeat_loop()),
        ]
        
        # Wait for all tasks
        await asyncio.gather(*self._tasks, return_exceptions=True)
        
    async def stop(self):
        """Stop the scheduler and cleanup."""
        logger.info("Stopping scheduler...")
        self._running = False
        
        # Cancel all tasks
        for task in self._tasks:
            task.cancel()
            
        # Cleanup connections
        if self._redis_client:
            await self._redis_client.disconnect()
        if self._bigquery_client:
            await self._bigquery_client.disconnect()
            
        logger.info("Scheduler stopped")
        
    async def _initialize_connections(self):
        """Initialize Redis and BigQuery connections."""
        try:
            self._redis_client = RedisClient()
            await self._redis_client.connect()
            logger.info("scheduler_redis_connected")
        except Exception as e:
            # FIX: Use f-string instead of error= kwarg
            logger.error(f"scheduler_redis_connection_failed error={e}")
            raise
            
        try:
            self._bigquery_client = BigQueryClient()
            await self._bigquery_client.connect()
            logger.info("scheduler_bigquery_connected")
        except Exception as e:
            # FIX: Use f-string instead of error= kwarg
            logger.error(f"scheduler_bigquery_connection_failed error={e}")
            # BigQuery is optional - log warning but continue
            logger.warning("scheduler_running_without_bigquery")
            self._bigquery_client = None
            
    async def _heartbeat_loop(self):
        """Simple heartbeat to show scheduler is alive."""
        while self._running:
            try:
                logger.info(f"Scheduler heartbeat: {datetime.utcnow().isoformat()}")
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                await asyncio.sleep(10)
                
    async def _event_ingestion_loop(self):
        """Background loop for ingesting events from BigQuery."""
        # Run every 15 minutes
        INGESTION_INTERVAL = 900  # 15 minutes in seconds
        
        while self._running:
            try:
                await self._ingest_events()
                
                # Wait for next iteration
                logger.info(f"Next ingestion in {INGESTION_INTERVAL} seconds")
                await asyncio.sleep(INGESTION_INTERVAL)
                
            except asyncio.CancelledError:
                logger.info("Ingestion loop cancelled")
                break
            except Exception as e:
                logger.error(f"Ingestion loop error: {e}")
                # Wait before retrying on error
                await asyncio.sleep(60)
                
    async def _ingest_events(self):
        """Perform event ingestion from BigQuery to PostgreSQL."""
        if not self._bigquery_client:
            logger.warning("Skipping ingestion - BigQuery not connected")
            return
            
        if not self._redis_client:
            logger.warning("Skipping ingestion - Redis not connected")
            return
            
        logger.info("Starting scheduled event ingestion...")
        
        try:
            async with get_db_context() as db:
                cache = CacheService(self._redis_client)
                
                service = EventService(
                    db=db,
                    cache=cache,
                    bigquery=self._bigquery_client,
                )
                
                # Ingest events from last 2 hours (with overlap to avoid missing data)
                stats = await service.ingest_recent_events(hours=2)
                
                # FIX: Use f-string for structured-like logging
                logger.info(
                    f"Scheduled ingestion completed: "
                    f"ingested={stats.get('ingested', 0)} "
                    f"errors={stats.get('errors', 0)} "
                    f"total_processed={stats.get('total_processed', 0)}"
                )
                
        except Exception as e:
            logger.error(f"Scheduled ingestion failed: {e}")
            raise


async def run_scheduler():
    """Main entry point for the scheduler."""
    scheduler = TaskScheduler()
    
    try:
        await scheduler.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    finally:
        await scheduler.stop()


if __name__ == "__main__":
    asyncio.run(run_scheduler())
