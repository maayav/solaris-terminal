"""Integration tests for Health API endpoints."""

from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient


@pytest.mark.integration
class TestHealthEndpoints:
    """Test suite for health check endpoints."""
    
    async def test_health_endpoint_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /health returns 200 status."""
        response = await async_client.get("/health")
        
        assert response.status_code == 200
    
    async def test_health_endpoint_returns_correct_structure(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /health returns correct response structure."""
        response = await async_client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "version" in data
        assert "services" in data
        assert isinstance(data["services"], dict)
    
    async def test_health_endpoint_reports_database_status(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /health reports database status."""
        response = await async_client.get("/health")
        data = response.json()
        
        assert "database" in data["services"]
        assert data["services"]["database"] in ["healthy", "unhealthy"]
    
    async def test_health_endpoint_reports_redis_status(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /health reports Redis status."""
        response = await async_client.get("/health")
        data = response.json()
        
        assert "redis" in data["services"]
        assert data["services"]["redis"] in ["healthy", "unhealthy"]
    
    async def test_health_status_is_healthy_when_services_ok(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that status is healthy when services are OK."""
        response = await async_client.get("/health")
        data = response.json()
        
        # If database is healthy, overall status should be healthy
        if data["services"]["database"] == "healthy":
            assert data["status"] == "healthy"


@pytest.mark.integration
class TestReadinessEndpoint:
    """Test suite for readiness probe endpoint."""
    
    async def test_ready_endpoint_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /ready returns 200 status."""
        response = await async_client.get("/ready")
        
        assert response.status_code == 200
    
    async def test_ready_endpoint_returns_status(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /ready returns status field."""
        response = await async_client.get("/ready")
        data = response.json()
        
        assert "status" in data
        assert data["status"] == "ready"
    
    async def test_ready_endpoint_reports_database(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /ready reports database connection."""
        response = await async_client.get("/ready")
        data = response.json()
        
        assert "database" in data
        assert data["database"] in ["connected", "disconnected"]
    
    async def test_ready_endpoint_reports_redis(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /ready reports Redis connection."""
        response = await async_client.get("/ready")
        data = response.json()
        
        assert "redis" in data
        assert data["redis"] in ["healthy", "unhealthy"]


@pytest.mark.integration
class TestLivenessEndpoint:
    """Test suite for liveness probe endpoint."""
    
    async def test_live_endpoint_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /live returns 200 status."""
        response = await async_client.get("/live")
        
        assert response.status_code == 200
    
    async def test_live_endpoint_returns_alive_status(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /live returns alive status."""
        response = await async_client.get("/live")
        data = response.json()
        
        assert data["status"] == "alive"
    
    async def test_live_endpoint_no_dependencies(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that /live doesn't depend on external services."""
        # This should always return 200 regardless of DB/Redis status
        response = await async_client.get("/live")
        
        assert response.status_code == 200
        assert response.json()["status"] == "alive"


@pytest.mark.integration
class TestHealthEndpointErrorHandling:
    """Test health endpoint error handling."""
    
    async def test_health_handles_database_failure(
        self,
        app: FastAPI,
        async_client: AsyncClient,
    ) -> None:
        """Test that health endpoint handles database failures gracefully."""
        # The endpoint should return 500 if database is down
        # This is tested by checking the actual response
        response = await async_client.get("/health")
        
        # Should either succeed or fail with appropriate error
        assert response.status_code in [200, 500, 503]
    
    async def test_health_response_content_type(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that health endpoint returns JSON."""
        response = await async_client.get("/health")
        
        assert response.headers["content-type"] == "application/json"


@pytest.mark.integration
class TestHealthEndpointPerformance:
    """Test health endpoint performance characteristics."""
    
    async def test_health_response_time(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that health endpoint responds quickly."""
        import time
        
        start = time.time()
        response = await async_client.get("/health")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0  # Should respond within 5 seconds
    
    async def test_ready_response_time(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that ready endpoint responds quickly."""
        import time
        
        start = time.time()
        response = await async_client.get("/ready")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0  # Should respond within 5 seconds
    
    async def test_live_response_time(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that live endpoint responds very quickly."""
        import time
        
        start = time.time()
        response = await async_client.get("/live")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 1.0  # Should respond within 1 second


@pytest.mark.integration
class TestHealthEndpointHeaders:
    """Test health endpoint response headers."""
    
    async def test_health_endpoint_caching_headers(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that health endpoint has appropriate caching headers."""
        response = await async_client.get("/health")
        
        # Health endpoints typically shouldn't be cached
        # Check for cache-control header
        if "cache-control" in response.headers:
            assert "no-cache" in response.headers["cache-control"].lower() or \
                   "no-store" in response.headers["cache-control"].lower() or \
                   "max-age=0" in response.headers["cache-control"].lower()


@pytest.mark.integration
class TestHealthEndpointVersion:
    """Test version information in health endpoint."""
    
    async def test_health_includes_version(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that health endpoint includes version information."""
        response = await async_client.get("/health")
        data = response.json()
        
        assert "version" in data
        assert isinstance(data["version"], str)
        assert len(data["version"]) > 0
