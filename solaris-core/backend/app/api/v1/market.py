"""Market data API endpoints."""

from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_cache_service, get_market_data_service
from app.services.cache_service import CacheService
from app.services.market_data_service import MarketDataService

logger = structlog.get_logger()
router = APIRouter(prefix="/market", tags=["Market Data"])


@router.get(
    "/quote/{symbol}",
    summary="Get stock quote",
    description="Get real-time quote data for a stock symbol.",
)
async def get_quote(
    symbol: str,
    service: MarketDataService = Depends(get_market_data_service),
) -> dict[str, Any]:
    """Get real-time quote for a symbol.
    
    Args:
        symbol: Stock symbol (e.g., AAPL, MSFT).
        service: Market data service instance.
        
    Returns:
        Quote data with price, change, volume, etc.
    """
    logger.debug("get_quote_request", symbol=symbol)
    
    try:
        return await service.get_quote(symbol)
    except Exception as e:
        logger.error("get_quote_error", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch quote for {symbol}",
        )


@router.get(
    "/quotes",
    summary="Get multiple quotes",
    description="Get real-time quotes for multiple stock symbols.",
)
async def get_quotes(
    symbols: Annotated[str, Query(description="Comma-separated list of symbols")],
    service: MarketDataService = Depends(get_market_data_service),
) -> list[dict[str, Any]]:
    """Get quotes for multiple symbols.
    
    Args:
        symbols: Comma-separated stock symbols (e.g., "AAPL,MSFT,GOOGL").
        service: Market data service instance.
        
    Returns:
        List of quote data.
    """
    symbol_list = [s.strip().upper() for s in symbols.split(",")]
    logger.debug("get_quotes_request", symbols=symbol_list)
    
    try:
        return await service.get_quotes(symbol_list)
    except Exception as e:
        logger.error("get_quotes_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch quotes",
        )


@router.get(
    "/overview",
    summary="Get market overview",
    description="Get comprehensive market overview with indices and headlines.",
)
async def get_market_overview(
    service: MarketDataService = Depends(get_market_data_service),
) -> dict[str, Any]:
    """Get market overview.
    
    Args:
        service: Market data service instance.
        
    Returns:
        Market overview with indices and news.
    """
    logger.debug("get_market_overview_request")
    
    try:
        return await service.get_market_overview()
    except Exception as e:
        logger.error("get_market_overview_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch market overview",
        )


@router.get(
    "/historical/{symbol}",
    summary="Get historical data",
    description="Get historical price data for a symbol.",
)
async def get_historical_data(
    symbol: str,
    interval: Annotated[str, Query(description="Time interval (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo)")] = "1d",
    period: Annotated[str, Query(description="Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)")] = "1y",
    service: MarketDataService = Depends(get_market_data_service),
) -> dict[str, Any]:
    """Get historical price data.
    
    Args:
        symbol: Stock symbol.
        interval: Time interval (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo).
        period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max).
        service: Market data service instance.
        
    Returns:
        Historical price data.
    """
    logger.debug("get_historical_data_request", symbol=symbol, interval=interval, period=period)
    
    try:
        return await service.get_historical_data(symbol, interval, period)
    except Exception as e:
        logger.error("get_historical_data_error", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch historical data for {symbol}",
        )


@router.get(
    "/technical/{symbol}",
    summary="Get technical indicators",
    description="Get technical indicators for a symbol.",
)
async def get_technical_indicators(
    symbol: str,
    indicators: Annotated[str | None, Query(description="Comma-separated indicators (SMA,EMA,RSI,MACD)")] = None,
    service: MarketDataService = Depends(get_market_data_service),
) -> dict[str, Any]:
    """Get technical indicators.
    
    Args:
        symbol: Stock symbol.
        indicators: Comma-separated list of indicators.
        service: Market data service instance.
        
    Returns:
        Technical indicator data.
    """
    indicator_list = None
    if indicators:
        indicator_list = [i.strip().upper() for i in indicators.split(",")]
    
    logger.debug("get_technical_indicators_request", symbol=symbol, indicators=indicator_list)
    
    try:
        return await service.get_technical_indicators(symbol, indicator_list)
    except Exception as e:
        logger.error("get_technical_indicators_error", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch technical indicators for {symbol}",
        )


@router.get(
    "/fundamentals/{symbol}",
    summary="Get company fundamentals",
    description="Get fundamental data for a company.",
)
async def get_company_fundamentals(
    symbol: str,
    service: MarketDataService = Depends(get_market_data_service),
) -> dict[str, Any]:
    """Get company fundamentals.
    
    Args:
        symbol: Stock symbol.
        service: Market data service instance.
        
    Returns:
        Company fundamental data.
    """
    logger.debug("get_company_fundamentals_request", symbol=symbol)
    
    try:
        return await service.get_company_fundamentals(symbol)
    except Exception as e:
        logger.error("get_company_fundamentals_error", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch fundamentals for {symbol}",
        )


@router.get(
    "/news",
    summary="Get market news",
    description="Get market news and headlines.",
)
async def get_news(
    category: Annotated[str, Query(description="News category (general, forex, crypto, merger)")] = "general",
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    service: MarketDataService = Depends(get_market_data_service),
) -> list[dict[str, Any]]:
    """Get market news.
    
    Args:
        category: News category.
        limit: Maximum number of news items.
        service: Market data service instance.
        
    Returns:
        List of news items.
    """
    logger.debug("get_news_request", category=category, limit=limit)
    
    try:
        return await service.get_news(category=category, limit=limit)
    except Exception as e:
        logger.error("get_news_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch news",
        )


@router.get(
    "/company-news/{symbol}",
    summary="Get company news",
    description="Get news specific to a company.",
)
async def get_company_news(
    symbol: str,
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    service: MarketDataService = Depends(get_market_data_service),
) -> list[dict[str, Any]]:
    """Get company-specific news.
    
    Args:
        symbol: Stock symbol.
        limit: Maximum number of news items.
        service: Market data service instance.
        
    Returns:
        List of news items.
    """
    logger.debug("get_company_news_request", symbol=symbol, limit=limit)
    
    try:
        return await service.get_news(symbols=[symbol], limit=limit)
    except Exception as e:
        logger.error("get_company_news_error", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch news for {symbol}",
        )


@router.get(
    "/search",
    summary="Search instruments",
    description="Search for stocks and other financial instruments.",
)
async def search_instruments(
    query: Annotated[str, Query(min_length=1, description="Search query")],
    service: MarketDataService = Depends(get_market_data_service),
) -> list[dict[str, Any]]:
    """Search for financial instruments.
    
    Args:
        query: Search query.
        service: Market data service instance.
        
    Returns:
        List of matching instruments.
    """
    logger.debug("search_instruments_request", query=query)
    
    try:
        return await service.search_instruments(query)
    except Exception as e:
        logger.error("search_instruments_error", query=query, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search instruments",
        )
