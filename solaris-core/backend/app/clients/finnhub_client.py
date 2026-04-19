"""Finnhub client for real-time financial market data."""

import asyncio
from datetime import datetime
from typing import Any

import httpx
import structlog

from app.config import settings
from app.core.circuit_breaker import CircuitBreaker, circuit_breaker_registry
from app.core.rate_limiter import RateLimiter, rate_limiter_registry

logger = structlog.get_logger()


class FinnhubClient:
    """Client for accessing Finnhub real-time financial data API.
    
    Provides methods to fetch:
    - Real-time stock quotes
    - Company profiles
    - Market news
    - Economic calendar
    - Market indices
    
    Uses rate limiting (60 calls/minute for free tier) and circuit breaker
    for resilience.
    """

    _instance: "FinnhubClient | None" = None
    _lock = asyncio.Lock()

    def __new__(cls) -> "FinnhubClient":
        """Singleton pattern to ensure single client instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize Finnhub client."""
        if hasattr(self, "_initialized"):
            return

        self._config = settings.finnhub
        self._client: httpx.AsyncClient | None = None
        
        # Circuit breaker for resilience
        self._circuit_breaker = circuit_breaker_registry.get("finnhub")
        
        # Rate limiter - Finnhub free tier: 60 calls/minute
        self._rate_limiter = rate_limiter_registry.get(
            name="finnhub",
            calls=self._config.rate_limit_per_minute,
            period=60,
        )
        
        self._initialized = True

    async def connect(self) -> None:
        """Establish HTTP client connection."""
        if self._client is not None:
            return

        headers = {
            "X-Finnhub-Token": self._config.api_key.get_secret_value() if self._config.api_key else "",
            "Accept": "application/json",
        }

        self._client = httpx.AsyncClient(
            base_url=self._config.base_url,
            headers=headers,
            timeout=self._config.timeout_seconds,
            follow_redirects=True,
        )

        logger.info("finnhub_client_connected")

    async def disconnect(self) -> None:
        """Close HTTP client connection."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info("finnhub_client_disconnected")

    async def _make_request(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Make authenticated request to Finnhub API.
        
        Args:
            endpoint: API endpoint path.
            params: Query parameters.
            
        Returns:
            JSON response data.
            
        Raises:
            httpx.HTTPError: On HTTP errors.
        """
        if not self._client:
            await self.connect()

        # Acquire rate limit token
        if not await self._rate_limiter.acquire():
            logger.warning("finnhub_rate_limit_exceeded", endpoint=endpoint)
            raise Exception("Rate limit exceeded for Finnhub API")

        async def _request():
            response = await self._client.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()

        try:
            return await self._circuit_breaker.call(_request)
        except Exception as e:
            logger.error(
                "finnhub_request_failed",
                endpoint=endpoint,
                error=str(e),
            )
            raise

    async def get_quote(self, symbol: str) -> dict[str, Any]:
        """Get real-time quote for a stock symbol.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL", "MSFT").
            
        Returns:
            Quote data including current price, change, etc.
        """
        logger.debug("finnhub_get_quote", symbol=symbol)
        
        data = await self._make_request("/quote", {"symbol": symbol.upper()})
        
        return {
            "symbol": symbol.upper(),
            "current_price": data.get("c"),
            "change": data.get("d"),
            "change_percent": data.get("dp"),
            "high": data.get("h"),
            "low": data.get("l"),
            "open": data.get("o"),
            "previous_close": data.get("pc"),
            "timestamp": datetime.now().isoformat(),
        }

    async def get_quotes(self, symbols: list[str]) -> list[dict[str, Any]]:
        """Get quotes for multiple symbols.
        
        Args:
            symbols: List of stock symbols.
            
        Returns:
            List of quote data.
        """
        logger.debug("finnhub_get_quotes", symbol_count=len(symbols))
        
        tasks = [self.get_quote(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        quotes = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning("finnhub_quote_failed", error=str(result))
            else:
                quotes.append(result)
        
        return quotes

    async def get_company_profile(self, symbol: str) -> dict[str, Any]:
        """Get company profile information.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            Company profile data.
        """
        logger.debug("finnhub_get_company_profile", symbol=symbol)
        
        data = await self._make_request("/stock/profile2", {"symbol": symbol.upper()})
        
        return {
            "symbol": symbol.upper(),
            "name": data.get("name"),
            "industry": data.get("finnhubIndustry"),
            "sector": data.get("sector"),
            "country": data.get("country"),
            "market_cap": data.get("marketCapitalization"),
            "website": data.get("weburl"),
            "logo": data.get("logo"),
        }

    async def get_market_news(self, category: str = "general", min_id: int = 0) -> list[dict[str, Any]]:
        """Get general market news.
        
        Args:
            category: News category (general, forex, crypto, merger).
            min_id: Minimum news ID to fetch from.
            
        Returns:
            List of news articles.
        """
        logger.debug("finnhub_get_market_news", category=category)
        
        params = {"category": category}
        if min_id > 0:
            params["minId"] = min_id
            
        data = await self._make_request("/news", params)
        
        return [
            {
                "id": item.get("id"),
                "headline": item.get("headline"),
                "source": item.get("source"),
                "url": item.get("url"),
                "summary": item.get("summary"),
                "image": item.get("image"),
                "datetime": datetime.fromtimestamp(item.get("datetime", 0)).isoformat() if item.get("datetime") else None,
                "category": item.get("category"),
            }
            for item in data
        ]

    async def get_company_news(self, symbol: str, from_date: str, to_date: str) -> list[dict[str, Any]]:
        """Get company-specific news.
        
        Args:
            symbol: Stock symbol.
            from_date: Start date (YYYY-MM-DD).
            to_date: End date (YYYY-MM-DD).
            
        Returns:
            List of news articles.
        """
        logger.debug("finnhub_get_company_news", symbol=symbol, from_date=from_date, to_date=to_date)
        
        data = await self._make_request(
            "/company-news",
            {
                "symbol": symbol.upper(),
                "from": from_date,
                "to": to_date,
            }
        )
        
        return [
            {
                "id": item.get("id"),
                "headline": item.get("headline"),
                "source": item.get("source"),
                "url": item.get("url"),
                "summary": item.get("summary"),
                "image": item.get("image"),
                "datetime": datetime.fromtimestamp(item.get("datetime", 0)).isoformat() if item.get("datetime") else None,
            }
            for item in data
        ]

    async def get_market_indices(self) -> list[dict[str, Any]]:
        """Get major market indices data.
        
        Returns:
            List of major indices with current values.
        """
        # Major indices symbols
        indices = ["^GSPC", "^DJI", "^IXIC", "^RUT", "^VIX"]
        
        logger.debug("finnhub_get_market_indices", indices=indices)
        
        quotes = await self.get_quotes(indices)
        
        index_names = {
            "^GSPC": "S&P 500",
            "^DJI": "Dow Jones",
            "^IXIC": "NASDAQ",
            "^RUT": "Russell 2000",
            "^VIX": "VIX",
        }
        
        for quote in quotes:
            quote["name"] = index_names.get(quote["symbol"], quote["symbol"])
        
        return quotes

    async def get_economic_calendar(self, from_date: str, to_date: str) -> list[dict[str, Any]]:
        """Get economic calendar events.
        
        Args:
            from_date: Start date (YYYY-MM-DD).
            to_date: End date (YYYY-MM-DD).
            
        Returns:
            List of economic events.
        """
        logger.debug("finnhub_get_economic_calendar", from_date=from_date, to_date=to_date)
        
        data = await self._make_request(
            "/calendar/economic",
            {"from": from_date, "to": to_date}
        )
        
        economic_data = data.get("economicCalendar", [])
        
        return [
            {
                "time": item.get("time"),
                "country": item.get("country"),
                "event": item.get("event"),
                "impact": item.get("impact"),
                "actual": item.get("actual"),
                "previous": item.get("previous"),
                "estimate": item.get("estimate"),
            }
            for item in economic_data
        ]

    async def search_symbols(self, query: str) -> list[dict[str, Any]]:
        """Search for stock symbols.
        
        Args:
            query: Search query.
            
        Returns:
            List of matching symbols.
        """
        logger.debug("finnhub_search_symbols", query=query)
        
        data = await self._make_request("/search", {"q": query})
        
        return [
            {
                "symbol": item.get("symbol"),
                "name": item.get("description"),
                "type": item.get("type"),
                "display_symbol": item.get("displaySymbol"),
            }
            for item in data.get("result", [])
        ]


# Global client instance
finnhub_client = FinnhubClient()
