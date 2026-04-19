"""Event API endpoints."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.api.deps import get_event_service
from app.models.schemas.event import (
    EventFilterParams,
    EventListResponse,
    EventResponse,
)
from app.services.event_service import EventService

logger = structlog.get_logger()
router = APIRouter()


@router.get(
    "",
    response_model=EventListResponse,
    summary="List events",
    description="Get a paginated list of events with optional filtering.",
)
async def list_events(
    filters: Annotated[EventFilterParams, Query()],
    service: EventService = Depends(get_event_service),
) -> EventListResponse:
    """Get events with filtering and pagination.
    
    Supports filtering by:
    - Date range (start_date, end_date)
    - Geographic bounds (min_lat, max_lat, min_lon, max_lon)
    - Country code
    - Event classification (event_code, quad_class)
    - Goldstein scale range
    - Actor countries
    
    Args:
        filters: Query filter parameters.
        service: Event service instance.
        
    Returns:
        Paginated list of events.
    """
    logger.debug(
        "list_events_request",
        page=filters.page,
        page_size=filters.page_size,
        has_location_filter=filters.has_location_filter(),
    )
    
    try:
        return await service.get_events(filters)
    except Exception as e:
        logger.error("list_events_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve events",
        )


@router.get(
    "/latest",
    response_model=list[EventResponse],
    summary="Get latest events",
    description="Get the most recent events without filtering.",
)
async def get_latest_events(
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    """Get most recent events.
    
    Args:
        limit: Maximum number of events to return.
        service: Event service instance.
        
    Returns:
        List of recent events.
    """
    logger.debug("latest_events_request", limit=limit)
    
    try:
        return await service.get_latest_events(limit=limit)
    except Exception as e:
        logger.error("latest_events_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve latest events",
        )


@router.get(
    "/{event_id}",
    response_model=EventResponse,
    summary="Get event by ID",
    description="Get detailed information about a specific event.",
    responses={
        404: {"description": "Event not found"},
    },
)
async def get_event(
    event_id: int,
    service: EventService = Depends(get_event_service),
) -> EventResponse:
    """Get single event by ID.
    
    Args:
        event_id: GDELT GlobalEventID.
        service: Event service instance.
        
    Returns:
        Event details.
        
    Raises:
        HTTPException: If event not found.
    """
    logger.debug("get_event_request", event_id=event_id)
    
    event = await service.get_event_by_id(event_id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event {event_id} not found",
        )
    
    return event


@router.get(
    "/bbox/search",
    response_model=list[EventResponse],
    summary="Search events by bounding box",
    description="Get events within a geographic bounding box.",
)
async def search_events_by_bbox(
    min_lat: Annotated[float, Query(ge=-90, le=90, description="Minimum latitude")],
    max_lat: Annotated[float, Query(ge=-90, le=90, description="Maximum latitude")],
    min_lon: Annotated[
        float, Query(ge=-180, le=180, description="Minimum longitude")
    ],
    max_lon: Annotated[
        float, Query(ge=-180, le=180, description="Maximum longitude")
    ],
    limit: Annotated[int, Query(ge=1, le=1000)] = 500,
    service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    """Get events within geographic bounds.
    
    Args:
        min_lat: Minimum latitude.
        max_lat: Maximum latitude.
        min_lon: Minimum longitude.
        max_lon: Maximum longitude.
        limit: Maximum number of events.
        service: Event service instance.
        
    Returns:
        List of events in the bounding box.
        
    Raises:
        HTTPException: If coordinates are invalid.
    """
    # Validate coordinates
    if min_lat > max_lat:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_lat must be less than or equal to max_lat",
        )
    if min_lon > max_lon:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_lon must be less than or equal to max_lon",
        )
    
    logger.debug(
        "bbox_search_request",
        bbox=[min_lon, min_lat, max_lon, max_lat],
        limit=limit,
    )
    
    try:
        return await service.get_events_by_bounding_box(
            min_lat=min_lat,
            max_lat=max_lat,
            min_lon=min_lon,
            max_lon=max_lon,
            limit=limit,
        )
    except Exception as e:
        logger.error("bbox_search_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search events by location",
        )
