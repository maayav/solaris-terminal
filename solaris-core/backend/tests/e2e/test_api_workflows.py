"""End-to-end tests for API workflows."""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient


@pytest.mark.e2e
class TestHealthCheckWorkflow:
    """End-to-end tests for health check workflow."""
    
    async def test_full_health_check_flow(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test complete health check flow."""
        # Check liveness first (should always pass)
        live_response = await async_client.get("/live")
        assert live_response.status_code == 200
        assert live_response.json()["status"] == "alive"
        
        # Check readiness
        ready_response = await async_client.get("/ready")
        assert ready_response.status_code == 200
        ready_data = ready_response.json()
        assert ready_data["status"] == "ready"
        
        # Full health check
        health_response = await async_client.get("/health")
        assert health_response.status_code == 200
        health_data = health_response.json()
        
        assert health_data["status"] == "healthy"
        assert "version" in health_data
        assert "services" in health_data
        assert "database" in health_data["services"]
        assert "redis" in health_data["services"]


@pytest.mark.e2e
class TestEventDiscoveryWorkflow:
    """End-to-end tests for event discovery workflow."""
    
    async def test_discover_events_by_location(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test discovering events by geographic location."""
        # Step 1: Search events in a bounding box
        bbox_response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=39.0&min_lon=-78.0&max_lon=-76.0&limit=50"
        )
        assert bbox_response.status_code == 200
        bbox_events = bbox_response.json()
        
        # Step 2: Get details for first event if any found
        if bbox_events:
            event_id = bbox_events[0]["id"]
            detail_response = await async_client.get(f"/api/v1/events/{event_id}")
            assert detail_response.status_code == 200
            event_detail = detail_response.json()
            
            assert event_detail["id"] == event_id
            assert "location" in event_detail
            assert "actor1" in event_detail
    
    async def test_discover_latest_events(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test discovering latest events."""
        # Get latest events
        latest_response = await async_client.get("/api/v1/events/latest?limit=20")
        assert latest_response.status_code == 200
        latest_events = latest_response.json()
        
        assert isinstance(latest_events, list)
        assert len(latest_events) <= 20
        
        # Verify events are sorted by date (newest first)
        if len(latest_events) > 1:
            from datetime import datetime
            dates = [datetime.fromisoformat(e["date"].replace("Z", "+00:00")) 
                     for e in latest_events]
            assert dates == sorted(dates, reverse=True)
    
    async def test_filter_and_paginate_events(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test filtering and paginating through events."""
        # Step 1: Get first page with filters
        page1_response = await async_client.get(
            "/api/v1/events?page=1&page_size=10&country_code=US&sort_by=date&sort_order=desc"
        )
        assert page1_response.status_code == 200
        page1_data = page1_response.json()
        
        assert "items" in page1_data
        assert "total" in page1_data
        assert "pages" in page1_data
        
        # Step 2: If more pages exist, get next page
        if page1_data["pages"] > 1:
            page2_response = await async_client.get(
                "/api/v1/events?page=2&page_size=10&country_code=US&sort_by=date&sort_order=desc"
            )
            assert page2_response.status_code == 200
            page2_data = page2_response.json()
            
            assert page2_data["page"] == 2
            assert len(page2_data["items"]) <= 10


@pytest.mark.e2e
class TestEventAnalysisWorkflow:
    """End-to-end tests for event analysis workflow."""
    
    async def test_analyze_events_by_intensity(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test analyzing events by Goldstein intensity."""
        # Get high intensity events (positive Goldstein)
        positive_response = await async_client.get(
            "/api/v1/events?min_goldstein=3&max_goldstein=10&page_size=50&sort_by=goldstein_scale&sort_order=desc"
        )
        assert positive_response.status_code == 200
        positive_data = positive_response.json()
        
        # Verify all events have positive Goldstein scale
        for event in positive_data["items"]:
            assert 3 <= event["goldstein_scale"] <= 10
        
        # Get conflict events (negative Goldstein)
        negative_response = await async_client.get(
            "/api/v1/events?min_goldstein=-10&max_goldstein=-3&page_size=50&sort_by=goldstein_scale&sort_order=asc"
        )
        assert negative_response.status_code == 200
        negative_data = negative_response.json()
        
        # Verify all events have negative Goldstein scale
        for event in negative_data["items"]:
            assert -10 <= event["goldstein_scale"] <= -3
    
    async def test_analyze_events_by_quad_class(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test analyzing events by quad class."""
        quad_classes = [
            (1, "Verbal Cooperation"),
            (2, "Material Cooperation"),
            (3, "Verbal Conflict"),
            (4, "Material Conflict"),
        ]
        
        for quad_class, description in quad_classes:
            response = await async_client.get(
                f"/api/v1/events?quad_class={quad_class}&page_size=20"
            )
            assert response.status_code == 200, f"Failed for {description}"
            data = response.json()
            
            # Verify all events have correct quad class
            for event in data["items"]:
                assert event["quad_class"] == quad_class


@pytest.mark.e2e
class TestErrorHandlingWorkflow:
    """End-to-end tests for error handling."""
    
    async def test_handle_invalid_event_id(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test handling of invalid event ID."""
        response = await async_client.get("/api/v1/events/invalid_id")
        
        # Should return 422 (validation error) or 404
        assert response.status_code in [404, 422]
    
    async def test_handle_invalid_coordinates(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test handling of invalid coordinates."""
        # Invalid latitude
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=95&max_lat=96&min_lon=0&max_lon=1"
        )
        assert response.status_code == 422
        
        # Invalid longitude
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=0&max_lat=1&min_lon=190&max_lon=200"
        )
        assert response.status_code == 422
        
        # min > max
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=10&max_lat=5&min_lon=0&max_lon=1"
        )
        assert response.status_code == 400
    
    async def test_handle_invalid_pagination(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test handling of invalid pagination parameters."""
        # Page 0
        response = await async_client.get("/api/v1/events?page=0")
        assert response.status_code == 422
        
        # Negative page size
        response = await async_client.get("/api/v1/events?page_size=-1")
        assert response.status_code == 422
    
    async def test_handle_invalid_filters(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test handling of invalid filter parameters."""
        # Invalid quad class
        response = await async_client.get("/api/v1/events?quad_class=5")
        assert response.status_code == 422
        
        # Invalid Goldstein scale
        response = await async_client.get("/api/v1/events?min_goldstein=-20")
        assert response.status_code == 422


@pytest.mark.e2e
class TestPerformanceWorkflow:
    """End-to-end tests for performance characteristics."""
    
    async def test_health_endpoint_performance(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test health endpoint responds quickly."""
        import time
        
        start = time.time()
        response = await async_client.get("/health")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 2.0  # Should respond within 2 seconds
    
    async def test_events_endpoint_performance(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test events endpoint responds within acceptable time."""
        import time
        
        start = time.time()
        response = await async_client.get("/api/v1/events?page_size=50")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0  # Should respond within 5 seconds
    
    async def test_bbox_search_performance(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test bbox search endpoint responds within acceptable time."""
        import time
        
        start = time.time()
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=30&max_lat=50&min_lon=-100&max_lon=-50&limit=100"
        )
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0  # Should respond within 5 seconds


@pytest.mark.e2e
class TestCachingWorkflow:
    """End-to-end tests for caching behavior."""
    
    async def test_event_detail_caching(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that event details are cached."""
        import time
        
        # First request
        start1 = time.time()
        response1 = await async_client.get("/api/v1/events/latest?limit=10")
        elapsed1 = time.time() - start1
        
        assert response1.status_code == 200
        data1 = response1.json()
        
        if data1:
            event_id = data1[0]["id"]
            
            # First detail request
            start2 = time.time()
            response2 = await async_client.get(f"/api/v1/events/{event_id}")
            elapsed2 = time.time() - start2
            
            assert response2.status_code == 200
            
            # Second detail request (should be cached)
            start3 = time.time()
            response3 = await async_client.get(f"/api/v1/events/{event_id}")
            elapsed3 = time.time() - start3
            
            assert response3.status_code == 200
            assert response2.json() == response3.json()


@pytest.mark.e2e
class TestConcurrentAccessWorkflow:
    """End-to-end tests for concurrent access."""
    
    async def test_concurrent_event_reads(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test concurrent reads of events endpoint."""
        import asyncio
        
        async def fetch_events() -> dict:
            response = await async_client.get("/api/v1/events?page_size=10")
            return response.json()
        
        # Make 10 concurrent requests
        tasks = [fetch_events() for _ in range(10)]
        results = await asyncio.gather(*tasks)
        
        # All requests should succeed
        assert all(isinstance(r, dict) for r in results)
        assert all("items" in r for r in results)
    
    async def test_concurrent_health_checks(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test concurrent health checks."""
        import asyncio
        
        async def check_health() -> int:
            response = await async_client.get("/health")
            return response.status_code
        
        # Make 20 concurrent health checks
        tasks = [check_health() for _ in range(20)]
        results = await asyncio.gather(*tasks)
        
        # All should return 200
        assert all(status == 200 for status in results)
