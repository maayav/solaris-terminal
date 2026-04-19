"""FastAPI application entry point."""

import sys
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import ORJSONResponse

from app.api.middleware.logging import LoggingMiddleware
from app.api.v1 import admin, events, health, market, macro, websocket
from app.api.v1.websocket import market_data_broadcast_task
from app.config import settings
from app.core.logging import configure_logging

logger = structlog.get_logger()


def create_application() -> FastAPI:
    """Create and configure the FastAPI application.
    
    Returns:
        FastAPI: Configured FastAPI application instance.
    """
    app = FastAPI(
        title="Solaris Terminal API",
        description="Financial & Geopolitical Event Intelligence Platform",
        version=settings.version,
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        openapi_url="/openapi.json" if settings.is_development else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )
    
    # Configure middleware (order matters - executed in reverse)
    _configure_middleware(app)
    
    # Configure routes
    _configure_routes(app)
    
    return app


def _configure_middleware(app: FastAPI) -> None:
    """Configure application middleware.
    
    Args:
        app: FastAPI application instance.
    """
    # CORS - Must be first to handle OPTIONS preflight before other middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
        max_age=86400,  # Cache preflight for 24 hours
    )
    
    # Gzip compression
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Request/Response logging
    app.add_middleware(LoggingMiddleware)


def _configure_routes(app: FastAPI) -> None:
    """Configure application routes.
    
    Args:
        app: FastAPI application instance.
    """
    # Health check (no versioning)
    app.include_router(health.router, tags=["Health"])
    
    # API v1 routes
    api_v1_prefix = "/api/v1"
    app.include_router(
        events.router,
        prefix=f"{api_v1_prefix}/events",
        tags=["Events"],
    )
    app.include_router(
        market.router,
        prefix=api_v1_prefix,
    )
    app.include_router(
        macro.router,
        prefix=api_v1_prefix,
    )
    app.include_router(
        admin.router,
        prefix=api_v1_prefix,
    )
    
    # WebSocket routes (no prefix)
    app.include_router(websocket.router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager.
    
    Handles startup and shutdown events.
    
    Args:
        app: FastAPI application instance.
    """
    # Startup
    configure_logging()
    logger.info(
        "application_starting",
        version=settings.version,
        environment=settings.environment,
        debug=settings.debug,
    )
    
    # Initialize database connection pool
    from app.models.database.session import engine
    from app.models.database.base import Base
    
    async with engine.begin() as conn:
        # In development, create tables if they don't exist
        # In production, use Alembic migrations
        if settings.is_development:
            await conn.run_sync(Base.metadata.create_all)
    
    logger.info("database_connected", pool_size=settings.db.pool_size)
    
    # Initialize Redis connection
    from app.clients.redis_client import RedisClient
    redis_client = RedisClient()
    await redis_client.connect()
    app.state.redis = redis_client
    logger.info("redis_connected")
    
    # Start background tasks
    import asyncio
    market_task = asyncio.create_task(market_data_broadcast_task())
    logger.info("background_tasks_started")
    
    yield
    
    # Shutdown
    logger.info("application_shutting_down")
    
    # Cancel background tasks
    market_task.cancel()
    try:
        await market_task
    except asyncio.CancelledError:
        pass
    
    # Close Redis connection
    await redis_client.disconnect()
    logger.info("redis_disconnected")
    
    # Close database connections
    await engine.dispose()
    logger.info("database_disconnected")


# Create application instance
app = create_application()


def main() -> None:
    """Run the application using uvicorn."""
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        workers=settings.workers if settings.is_production else 1,
        reload=settings.is_development,
        log_level=settings.logging.level.lower(),
        access_log=False,  # We use structlog for access logs
    )


if __name__ == "__main__":
    main()
