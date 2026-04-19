"""Macroeconomic data API endpoints."""

from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_cache_service, get_macro_data_service
from app.services.cache_service import CacheService
from app.services.macro_data_service import MacroDataService

logger = structlog.get_logger()
router = APIRouter(prefix="/macro", tags=["Macroeconomic Data"])


@router.get(
    "/indicator/{series_id}",
    summary="Get economic indicator",
    description="Get data for a specific FRED economic indicator.",
)
async def get_indicator(
    series_id: str,
    start_date: Annotated[str | None, Query(description="Start date (YYYY-MM-DD)")] = None,
    end_date: Annotated[str | None, Query(description="End date (YYYY-MM-DD)")] = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, Any]:
    """Get economic indicator data.
    
    Args:
        series_id: FRED series ID (e.g., GDP, UNRATE, CPIAUCSL).
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).
        limit: Maximum number of observations.
        service: Macro data service instance.
        
    Returns:
        Indicator data with observations.
    """
    logger.debug(
        "get_indicator_request",
        series_id=series_id,
        start_date=start_date,
        end_date=end_date,
    )
    
    try:
        return await service.get_indicator(series_id, start_date, end_date, limit)
    except Exception as e:
        logger.error("get_indicator_error", series_id=series_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch indicator {series_id}",
        )


@router.get(
    "/indicators",
    summary="Get multiple indicators",
    description="Get data for multiple economic indicators.",
)
async def get_indicators(
    series_ids: Annotated[str, Query(description="Comma-separated FRED series IDs")],
    start_date: Annotated[str | None, Query(description="Start date (YYYY-MM-DD)")] = None,
    end_date: Annotated[str | None, Query(description="End date (YYYY-MM-DD)")] = None,
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, dict[str, Any]]:
    """Get multiple economic indicators.
    
    Args:
        series_ids: Comma-separated FRED series IDs.
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).
        service: Macro data service instance.
        
    Returns:
        Dictionary of indicator data.
    """
    id_list = [s.strip().upper() for s in series_ids.split(",")]
    logger.debug("get_indicators_request", series_ids=id_list)
    
    try:
        return await service.get_indicators(id_list, start_date, end_date)
    except Exception as e:
        logger.error("get_indicators_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch indicators",
        )


@router.get(
    "/category/{category}",
    summary="Get category indicators",
    description="Get all indicators for a category.",
)
async def get_category_indicators(
    category: str,
    start_date: Annotated[str | None, Query(description="Start date (YYYY-MM-DD)")] = None,
    end_date: Annotated[str | None, Query(description="End date (YYYY-MM-DD)")] = None,
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, dict[str, Any]]:
    """Get indicators for a category.
    
    Args:
        category: Category name (growth, inflation, employment, monetary, sentiment, housing, trade, commodities).
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).
        service: Macro data service instance.
        
    Returns:
        Dictionary of indicator data for the category.
    """
    logger.debug("get_category_indicators_request", category=category)
    
    try:
        return await service.get_category_indicators(category, start_date, end_date)
    except Exception as e:
        logger.error("get_category_indicators_error", category=category, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch category indicators for {category}",
        )


@router.get(
    "/dashboard",
    summary="Get macro dashboard",
    description="Get comprehensive macroeconomic dashboard with key indicators.",
)
async def get_dashboard(
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, Any]:
    """Get macroeconomic dashboard.
    
    Args:
        service: Macro data service instance.
        
    Returns:
        Dashboard with key indicators from all categories.
    """
    logger.debug("get_dashboard_request")
    
    try:
        return await service.get_dashboard()
    except Exception as e:
        logger.error("get_dashboard_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard",
        )


@router.get(
    "/search",
    summary="Search indicators",
    description="Search for FRED economic indicators.",
)
async def search_indicators(
    query: Annotated[str, Query(min_length=1, description="Search query")],
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    service: MacroDataService = Depends(get_macro_data_service),
) -> list[dict[str, Any]]:
    """Search for economic indicators.
    
    Args:
        query: Search query.
        limit: Maximum number of results.
        service: Macro data service instance.
        
    Returns:
        List of matching indicators.
    """
    logger.debug("search_indicators_request", query=query)
    
    try:
        return await service.search_indicators(query, limit)
    except Exception as e:
        logger.error("search_indicators_error", query=query, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search indicators",
        )


@router.get(
    "/indicator/{series_id}/metadata",
    summary="Get indicator metadata",
    description="Get metadata for a FRED economic indicator.",
)
async def get_indicator_metadata(
    series_id: str,
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, Any]:
    """Get indicator metadata.
    
    Args:
        series_id: FRED series ID.
        service: Macro data service instance.
        
    Returns:
        Indicator metadata.
    """
    logger.debug("get_indicator_metadata_request", series_id=series_id)
    
    try:
        return await service.get_indicator_metadata(series_id)
    except Exception as e:
        logger.error("get_indicator_metadata_error", series_id=series_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch metadata for {series_id}",
        )


@router.get(
    "/yield-curve",
    summary="Get yield curve",
    description="Get current US Treasury yield curve data.",
)
async def get_yield_curve(
    service: MacroDataService = Depends(get_macro_data_service),
) -> dict[str, Any]:
    """Get yield curve data.
    
    Args:
        service: Macro data service instance.
        
    Returns:
        Yield curve data with spreads.
    """
    logger.debug("get_yield_curve_request")
    
    try:
        return await service.get_yield_curve()
    except Exception as e:
        logger.error("get_yield_curve_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch yield curve",
        )


@router.get(
    "/categories",
    summary="Get indicator categories",
    description="Get list of available indicator categories.",
)
async def get_categories() -> dict[str, list[str]]:
    """Get available indicator categories.
    
    Returns:
        Dictionary of categories and their indicators.
    """
    return {
        "categories": {
            "growth": ["GDP", "GDPC1", "INDPRO", "PAYEMS"],
            "inflation": ["CPIAUCSL", "PCE", "T10YIE", "PPIACO"],
            "employment": ["UNRATE", "PAYEMS", "ICSA", "IC4WSA"],
            "monetary": ["FEDFUNDS", "M2SL", "WALCL"],
            "sentiment": ["UMCSENT", "VIXCLS"],
            "housing": ["HOUST", "MORTGAGE30US"],
            "trade": ["DEXUSEU", "DEXCHUS", "BOPGSTB"],
            "commodities": ["DCOILWTICO", "GOLDAMGBD228NLBM"],
        }
    }
