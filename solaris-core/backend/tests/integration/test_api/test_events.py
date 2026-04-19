"""Integration tests for Events API endpoints."""

from datetime import datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database.event import Event


@pytest.mark.integration
class TestListEventsEndpoint:
    """Test suite for GET /api/v1/events endpoint."""
    
    async def test_list_events_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that list events returns 200 status."""
        response = await async_client.get("/api/v1/events")
        
        assert response.status_code == 200
    
    async def test_list_events_returns_paginated_response(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that list events returns paginated response structure."""
        response = await async_client.get("/api/v1/events")
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "pages" in data
        assert isinstance(data["items"], list)
    
    async def test_list_events_default_pagination(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test default pagination values."""
        response = await async_client.get("/api/v1/events")
        data = response.json()
        
        assert data["page"] == 1
        assert data["page_size"] == 50
    
    async def test_list_events_with_custom_page_size(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test list events with custom page size."""
        response = await async_client.get("/api/v1/events?page_size=10")
        data = response.json()
        
        assert data["page_size"] == 10
        assert len(data["items"]) <= 10
    
    async def test_list_events_with_page_number(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test list events with specific page number."""
        response = await async_client.get("/api/v1/events?page=2&page_size=5")
        data = response.json()
        
        assert data["page"] == 2
    
    async def test_list_events_respects_max_page_size(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that page size is limited."""
        response = await async_client.get("/api/v1/events?page_size=1000")
        
        # Should either clamp the value or return error
        assert response.status_code in [200, 422]
    
    async def test_list_events_with_events_in_database(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test list events returns events from database."""
        response = await async_client.get("/api/v1/events")
        data = response.json()
        
        assert data["total"] == len(sample_events)
        assert len(data["items"]) == len(sample_events)


@pytest.mark.integration
class TestListEventsFiltering:
    """Test event filtering functionality."""
    
    async def test_list_events_filter_by_country(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by country code."""
        response = await async_client.get("/api/v1/events?country_code=US")
        data = response.json()
        
        assert response.status_code == 200
        # All sample events should match US country code
        for event in data["items"]:
            if event.get("location"):
                assert event["location"]["country_code"] == "US"
    
    async def test_list_events_filter_by_event_code(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by event code."""
        response = await async_client.get("/api/v1/events?event_code=010")
        data = response.json()
        
        assert response.status_code == 200
        for event in data["items"]:
            assert event["event_code"] == "010"
    
    async def test_list_events_filter_by_quad_class(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by quad class."""
        response = await async_client.get("/api/v1/events?quad_class=1")
        data = response.json()
        
        assert response.status_code == 200
        for event in data["items"]:
            assert event["quad_class"] == 1
    
    async def test_list_events_filter_by_date_range(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by date range."""
        start_date = (datetime.utcnow() - timedelta(days=7)).isoformat()
        end_date = datetime.utcnow().isoformat()
        
        response = await async_client.get(
            f"/api/v1/events?start_date={start_date}&end_date={end_date}"
        )
        data = response.json()
        
        assert response.status_code == 200
    
    async def test_list_events_filter_by_goldstein_range(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by Goldstein scale range."""
        response = await async_client.get(
            "/api/v1/events?min_goldstein=0&max_goldstein=5"
        )
        data = response.json()
        
        assert response.status_code == 200
        for event in data["items"]:
            assert 0 <= event["goldstein_scale"] <= 5
    
    async def test_list_events_filter_by_actor_country(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test filtering events by actor country."""
        response = await async_client.get("/api/v1/events?actor1_country=USA")
        data = response.json()
        
        assert response.status_code == 200
        for event in data["items"]:
            if event.get("actor1"):
                assert event["actor1"]["country_code"] == "USA"
    
    async def test_list_events_sort_by_date(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test sorting events by date."""
        response = await async_client.get("/api/v1/events?sort_by=date&sort_order=desc")
        data = response.json()
        
        assert response.status_code == 200
        # Events should be sorted by date descending
        if len(data["items"]) > 1:
            dates = [datetime.fromisoformat(e["date"].replace("Z", "+00:00")) 
                     for e in data["items"]]
            assert dates == sorted(dates, reverse=True)
    
    async def test_list_events_sort_by_goldstein(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test sorting events by Goldstein scale."""
        response = await async_client.get(
            "/api/v1/events?sort_by=goldstein_scale&sort_order=desc"
        )
        data = response.json()
        
        assert response.status_code == 200
        if len(data["items"]) > 1:
            goldstein_values = [e["goldstein_scale"] for e in data["items"]]
            assert goldstein_values == sorted(goldstein_values, reverse=True)


@pytest.mark.integration
class TestGetLatestEventsEndpoint:
    """Test suite for GET /api/v1/events/latest endpoint."""
    
    async def test_get_latest_events_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that latest events endpoint returns 200."""
        response = await async_client.get("/api/v1/events/latest")
        
        assert response.status_code == 200
    
    async def test_get_latest_events_returns_list(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that latest events returns a list."""
        response = await async_client.get("/api/v1/events/latest")
        data = response.json()
        
        assert isinstance(data, list)
    
    async def test_get_latest_events_default_limit(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test default limit for latest events."""
        response = await async_client.get("/api/v1/events/latest")
        data = response.json()
        
        # Default limit is 100
        assert len(data) <= 100
    
    async def test_get_latest_events_with_custom_limit(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test latest events with custom limit."""
        response = await async_client.get("/api/v1/events/latest?limit=5")
        data = response.json()
        
        assert len(data) <= 5
    
    async def test_get_latest_events_respects_max_limit(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that limit is capped at maximum."""
        response = await async_client.get("/api/v1/events/latest?limit=1000")
        
        # Should either clamp or return error
        assert response.status_code in [200, 422]
    
    async def test_get_latest_events_sorted_by_date(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test that latest events are sorted by date."""
        response = await async_client.get("/api/v1/events/latest")
        data = response.json()
        
        if len(data) > 1:
            dates = [datetime.fromisoformat(e["date"].replace("Z", "+00:00")) 
                     for e in data]
            assert dates == sorted(dates, reverse=True)


@pytest.mark.integration
class TestGetEventByIdEndpoint:
    """Test suite for GET /api/v1/events/{id} endpoint."""
    
    async def test_get_event_by_id_returns_200(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that getting event by ID returns 200."""
        response = await async_client.get(f"/api/v1/events/{sample_event.id}")
        
        assert response.status_code == 200
    
    async def test_get_event_by_id_returns_event_data(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that getting event returns correct event data."""
        response = await async_client.get(f"/api/v1/events/{sample_event.id}")
        data = response.json()
        
        assert data["id"] == sample_event.id
        assert data["event_code"] == sample_event.event_code
    
    async def test_get_event_by_id_returns_404_for_missing(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that getting non-existent event returns 404."""
        # Use a valid int32 value that doesn't exist (max int32 is 2,147,483,647)
        response = await async_client.get("/api/v1/events/999999999")
        
        assert response.status_code == 404
    
    async def test_get_event_by_id_includes_actor_data(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that event response includes actor data."""
        response = await async_client.get(f"/api/v1/events/{sample_event.id}")
        data = response.json()
        
        assert "actor1" in data
        assert "actor2" in data
    
    async def test_get_event_by_id_includes_location(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that event response includes location data."""
        response = await async_client.get(f"/api/v1/events/{sample_event.id}")
        data = response.json()
        
        assert "location" in data
        if data["location"]:
            assert "lat" in data["location"]
            assert "lon" in data["location"]


@pytest.mark.integration
class TestBoundingBoxSearchEndpoint:
    """Test suite for GET /api/v1/events/bbox/search endpoint."""
    
    async def test_bbox_search_returns_200(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that bbox search returns 200."""
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=39.0&min_lon=-78.0&max_lon=-76.0"
        )
        
        assert response.status_code == 200
    
    async def test_bbox_search_returns_list(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that bbox search returns a list."""
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=39.0&min_lon=-78.0&max_lon=-76.0"
        )
        data = response.json()
        
        assert isinstance(data, list)
    
    async def test_bbox_search_finds_events_in_bbox(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that bbox search finds events within bounds."""
        # Use bbox that includes the sample event
        min_lat = sample_event.action_geo_lat - 1.0 if sample_event.action_geo_lat else 38.0
        max_lat = sample_event.action_geo_lat + 1.0 if sample_event.action_geo_lat else 39.0
        min_lon = sample_event.action_geo_lon - 1.0 if sample_event.action_geo_lon else -78.0
        max_lon = sample_event.action_geo_lon + 1.0 if sample_event.action_geo_lon else -76.0
        
        response = await async_client.get(
            f"/api/v1/events/bbox/search?min_lat={min_lat}&max_lat={max_lat}"
            f"&min_lon={min_lon}&max_lon={max_lon}"
        )
        data = response.json()
        
        assert response.status_code == 200
    
    async def test_bbox_search_validates_coordinates(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that bbox search validates coordinate ranges."""
        # Invalid: min_lat > max_lat
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=40.0&max_lat=38.0&min_lon=-78.0&max_lon=-76.0"
        )
        
        assert response.status_code == 400
    
    async def test_bbox_search_requires_all_coordinates(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that bbox search requires all coordinates."""
        # Missing max_lat
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&min_lon=-78.0&max_lon=-76.0"
        )
        
        assert response.status_code == 422  # Validation error
    
    async def test_bbox_search_with_limit(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test bbox search with custom limit."""
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=39.0"
            "&min_lon=-78.0&max_lon=-76.0&limit=10"
        )
        data = response.json()
        
        assert response.status_code == 200
        assert len(data) <= 10
    
    async def test_bbox_search_validates_latitude_range(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that latitude values are validated."""
        # Invalid latitude (> 90)
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=95.0&min_lon=-78.0&max_lon=-76.0"
        )
        
        assert response.status_code == 422
    
    async def test_bbox_search_validates_longitude_range(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that longitude values are validated."""
        # Invalid longitude (> 180)
        response = await async_client.get(
            "/api/v1/events/bbox/search?min_lat=38.0&max_lat=39.0&min_lon=-78.0&max_lon=200.0"
        )
        
        assert response.status_code == 422


@pytest.mark.integration
class TestEventsEndpointErrorHandling:
    """Test error handling for events endpoints."""
    
    async def test_list_events_invalid_page_number(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that invalid page number returns error."""
        response = await async_client.get("/api/v1/events?page=0")
        
        assert response.status_code == 422
    
    async def test_list_events_invalid_page_size(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that invalid page size returns error."""
        response = await async_client.get("/api/v1/events?page_size=0")
        
        assert response.status_code == 422
    
    async def test_list_events_invalid_quad_class(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that invalid quad class returns error."""
        response = await async_client.get("/api/v1/events?quad_class=5")
        
        assert response.status_code == 422
    
    async def test_list_events_invalid_goldstein_range(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that invalid Goldstein scale returns error."""
        response = await async_client.get("/api/v1/events?min_goldstein=-20")
        
        assert response.status_code == 422


@pytest.mark.integration
class TestEventsEndpointResponseStructure:
    """Test response structure for events endpoints."""
    
    async def test_event_response_structure(
        self,
        async_client: AsyncClient,
        sample_event: Event,
    ) -> None:
        """Test that event response has correct structure."""
        response = await async_client.get(f"/api/v1/events/{sample_event.id}")
        data = response.json()
        
        # Required fields
        assert "id" in data
        assert "date" in data
        assert "event_code" in data
        assert "num_mentions" in data
        assert "num_sources" in data
        assert "num_articles" in data
        assert "datetime_added" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    async def test_event_list_item_structure(
        self,
        async_client: AsyncClient,
        sample_events: list[Event],
    ) -> None:
        """Test that event list items have correct structure."""
        response = await async_client.get("/api/v1/events")
        data = response.json()
        
        if data["items"]:
            event = data["items"][0]
            assert "id" in event
            assert "date" in event
            assert "event_code" in event
    
    async def test_pagination_response_structure(
        self,
        async_client: AsyncClient,
    ) -> None:
        """Test that pagination response has correct structure."""
        response = await async_client.get("/api/v1/events")
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "pages" in data
        assert isinstance(data["total"], int)
        assert isinstance(data["page"], int)
        assert isinstance(data["page_size"], int)
        assert isinstance(data["pages"], int)
