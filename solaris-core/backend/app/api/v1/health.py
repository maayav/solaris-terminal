"""Health check endpoints."""

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.redis_client import RedisClient
from app.models.database.session import get_db_session

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    version: str
    services: dict[str, str]


class HealthCheckError(Exception):
    """Exception raised when a health check fails."""

    pass


async def get_redis_health(request: Request) -> str:
    """Check Redis health.
    
    Args:
        request: FastAPI request object.
        
    Returns:
        'healthy' if Redis is accessible, 'unhealthy' otherwise.
    """
    try:
        redis: RedisClient = request.app.state.redis
        await redis._client.ping()
        return "healthy"
    except Exception:
        return "unhealthy"


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check endpoint",
    description="Returns the health status of the API and its dependencies.",
)
async def health_check(
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> HealthResponse:
    """Check the health of the API and its dependencies.
    
    Args:
        request: FastAPI request object.
        db: Database session dependency.
        
    Returns:
        Health status information.
        
    Raises:
        HealthCheckError: If a critical service is unhealthy.
    """
    from app.config import settings

    services: dict[str, str] = {}

    # Check database
    try:
        from sqlalchemy import text
        result = await db.execute(text("SELECT 1"))
        # Just execute the query, don't await scalar() on an int
        _ = result.scalar()
        services["database"] = "healthy"
    except Exception as e:
        services["database"] = "unhealthy"
        raise HealthCheckError(f"Database connection failed: {e}")

    # Check Redis
    services["redis"] = await get_redis_health(request)
    if services["redis"] == "unhealthy":
        # Redis is not critical, don't fail health check
        logger = __import__("structlog").get_logger()
        logger.warning("redis_health_check_failed")

    return HealthResponse(
        status="healthy",
        version=settings.version,
        services=services,
    )


@router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness probe",
    description="Kubernetes-style readiness probe endpoint.",
)
async def readiness_probe(
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    """Check if the application is ready to receive traffic.
    
    Args:
        request: FastAPI request object.
        db: Database session dependency.
        
    Returns:
        Readiness status.
    """
    # Check critical dependencies
    try:
        from sqlalchemy import text
        await db.execute(text("SELECT 1"))
    except Exception:
        raise HealthCheckError("Database not ready")

    # Check Redis (optional for readiness)
    redis_status = await get_redis_health(request)

    return {
        "status": "ready",
        "database": "connected",
        "redis": redis_status,
    }


@router.get(
    "/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness probe",
    description="Kubernetes-style liveness probe endpoint.",
)
async def liveness_probe() -> dict[str, str]:
    """Check if the application is alive.
    
    Returns:
        Liveness status.
    """
    return {"status": "alive"}
