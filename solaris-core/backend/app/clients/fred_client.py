"""FRED client for macroeconomic time series data."""

import asyncio
from datetime import datetime, timedelta
from typing import Any

import httpx
import structlog

from app.config import settings
from app.core.circuit_breaker import CircuitBreaker, circuit_breaker_registry
from app.core.rate_limiter import RateLimiter, rate_limiter_registry

logger = structlog.get_logger()


class FREDClient:
    """Client for accessing FRED (Federal Reserve Economic Data) API.
    
    Provides methods to fetch:
    - Economic time series data (GDP, unemployment, inflation, etc.)
    - Series metadata and information
    - Category data
    - Releases and vintage dates
    
    Uses rate limiting (120 calls/day for free tier) and circuit breaker
    for resilience.
    """

    _instance: "FREDClient | None" = None
    _lock = asyncio.Lock()

    def __new__(cls) -> "FREDClient":
        """Singleton pattern to ensure single client instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize FRED client."""
        if hasattr(self, "_initialized"):
            return

        self._config = settings.fred
        self._client: httpx.AsyncClient | None = None
        
        # Circuit breaker for resilience
        self._circuit_breaker = circuit_breaker_registry.get("fred")
        
        # Rate limiter - FRED free tier: 120 calls/day
        # We distribute this as 5 calls per hour to be safe
        self._rate_limiter = rate_limiter_registry.get(
            name="fred",
            calls=5,
            period=3600,  # 1 hour
        )
        
        self._initialized = True

    async def connect(self) -> None:
        """Establish HTTP client connection."""
        if self._client is not None:
            return

        self._client = httpx.AsyncClient(
            base_url=self._config.base_url,
            timeout=self._config.timeout_seconds,
            follow_redirects=True,
        )

        logger.info("fred_client_connected")

    async def disconnect(self) -> None:
        """Close HTTP client connection."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info("fred_client_disconnected")

    async def _make_request(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Make authenticated request to FRED API.
        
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

        params = params or {}
        params["api_key"] = self._config.api_key.get_secret_value() if self._config.api_key else ""
        params["file_type"] = "json"

        # Acquire rate limit token
        if not await self._rate_limiter.acquire():
            logger.warning("fred_rate_limit_exceeded", endpoint=endpoint)
            raise Exception("Rate limit exceeded for FRED API")

        async def _request():
            response = await self._client.get(f"/{endpoint}", params=params)
            response.raise_for_status()
            return response.json()

        try:
            return await self._circuit_breaker.call(_request)
        except Exception as e:
            logger.error(
                "fred_request_failed",
                endpoint=endpoint,
                error=str(e),
            )
            raise

    async def get_series_data(
        self,
        series_id: str,
        observation_start: str | None = None,
        observation_end: str | None = None,
        frequency: str | None = None,
        units: str | None = None,
        limit: int = 1000,
    ) -> dict[str, Any]:
        """Get time series data for a FRED series.
        
        Args:
            series_id: FRED series ID (e.g., "GDP", "UNRATE", "CPIAUCSL").
            observation_start: Start date (YYYY-MM-DD).
            observation_end: End date (YYYY-MM-DD).
            frequency: Data frequency (d, w, bw, m, q, sa, a).
            units: Units transformation (lin, chg, ch1, pch, pc1, pca, cch, cca, log).
            limit: Maximum number of observations.
            
        Returns:
            Time series data with observations.
        """
        logger.debug(
            "fred_get_series_data",
            series_id=series_id,
            start=observation_start,
            end=observation_end,
        )
        
        params = {
            "series_id": series_id.upper(),
            "limit": limit,
            "sort_order": "desc",
        }
        
        if observation_start:
            params["observation_start"] = observation_start
        if observation_end:
            params["observation_end"] = observation_end
        if frequency:
            params["frequency"] = frequency
        if units:
            params["units"] = units
        
        data = await self._make_request("series/observations", params)
        
        observations = data.get("observations", [])
        
        return {
            "series_id": series_id.upper(),
            "count": len(observations),
            "observations": [
                {
                    "date": obs.get("date"),
                    "value": float(obs.get("value")) if obs.get("value") not in [".", "", None] else None,
                }
                for obs in observations
            ],
        }

    async def get_series_info(self, series_id: str) -> dict[str, Any]:
        """Get metadata for a FRED series.
        
        Args:
            series_id: FRED series ID.
            
        Returns:
            Series metadata.
        """
        logger.debug("fred_get_series_info", series_id=series_id)
        
        params = {"series_id": series_id.upper()}
        
        data = await self._make_request("series", params)
        
        series = data.get("seriess", [{}])[0] if data.get("seriess") else {}
        
        return {
            "id": series.get("id"),
            "title": series.get("title"),
            "observation_start": series.get("observation_start"),
            "observation_end": series.get("observation_end"),
            "frequency": series.get("frequency"),
            "frequency_short": series.get("frequency_short"),
            "units": series.get("units"),
            "units_short": series.get("units_short"),
            "seasonal_adjustment": series.get("seasonal_adjustment"),
            "seasonal_adjustment_short": series.get("seasonal_adjustment_short"),
            "last_updated": series.get("last_updated"),
            "popularity": series.get("popularity"),
            "notes": series.get("notes"),
        }

    async def search_series(self, search_text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search for FRED series.
        
        Args:
            search_text: Search query.
            limit: Maximum number of results.
            
        Returns:
            List of matching series.
        """
        logger.debug("fred_search_series", search_text=search_text)
        
        params = {
            "search_text": search_text,
            "limit": limit,
        }
        
        data = await self._make_request("series/search", params)
        
        return [
            {
                "id": series.get("id"),
                "title": series.get("title"),
                "observation_start": series.get("observation_start"),
                "observation_end": series.get("observation_end"),
                "frequency": series.get("frequency"),
                "frequency_short": series.get("frequency_short"),
                "units": series.get("units"),
                "units_short": series.get("units_short"),
                "seasonal_adjustment": series.get("seasonal_adjustment"),
                "popularity": series.get("popularity"),
            }
            for series in data.get("seriess", [])
        ]

    async def get_category(self, category_id: int = 0) -> dict[str, Any]:
        """Get category information.
        
        Args:
            category_id: Category ID (0 for root).
            
        Returns:
            Category information.
        """
        logger.debug("fred_get_category", category_id=category_id)
        
        params = {"category_id": category_id}
        
        data = await self._make_request("category", params)
        
        categories = data.get("categories", [])
        return categories[0] if categories else {}

    async def get_category_children(self, category_id: int = 0) -> list[dict[str, Any]]:
        """Get child categories.
        
        Args:
            category_id: Parent category ID.
            
        Returns:
            List of child categories.
        """
        logger.debug("fred_get_category_children", category_id=category_id)
        
        params = {"category_id": category_id}
        
        data = await self._make_request("category/children", params)
        
        return data.get("categories", [])

    async def get_category_series(self, category_id: int, limit: int = 20) -> list[dict[str, Any]]:
        """Get series in a category.
        
        Args:
            category_id: Category ID.
            limit: Maximum number of series.
            
        Returns:
            List of series in the category.
        """
        logger.debug("fred_get_category_series", category_id=category_id)
        
        params = {
            "category_id": category_id,
            "limit": limit,
        }
        
        data = await self._make_request("category/series", params)
        
        return [
            {
                "id": series.get("id"),
                "title": series.get("title"),
                "observation_start": series.get("observation_start"),
                "observation_end": series.get("observation_end"),
                "frequency": series.get("frequency"),
                "frequency_short": series.get("frequency_short"),
                "units": series.get("units"),
                "popularity": series.get("popularity"),
            }
            for series in data.get("seriess", [])
        ]

    async def get_releases(self, limit: int = 20) -> list[dict[str, Any]]:
        """Get all releases.
        
        Args:
            limit: Maximum number of releases.
            
        Returns:
            List of releases.
        """
        logger.debug("fred_get_releases")
        
        params = {"limit": limit}
        
        data = await self._make_request("releases", params)
        
        return [
            {
                "id": release.get("id"),
                "name": release.get("name"),
                "press_release": release.get("press_release"),
                "link": release.get("link"),
            }
            for release in data.get("releases", [])
        ]

    async def get_release_series(self, release_id: int, limit: int = 20) -> list[dict[str, Any]]:
        """Get series for a release.
        
        Args:
            release_id: Release ID.
            limit: Maximum number of series.
            
        Returns:
            List of series.
        """
        logger.debug("fred_get_release_series", release_id=release_id)
        
        params = {
            "release_id": release_id,
            "limit": limit,
        }
        
        data = await self._make_request("release/series", params)
        
        return [
            {
                "id": series.get("id"),
                "title": series.get("title"),
                "observation_start": series.get("observation_start"),
                "observation_end": series.get("observation_end"),
                "frequency": series.get("frequency"),
            }
            for series in data.get("seriess", [])
        ]

    async def get_multiple_series(
        self,
        series_ids: list[str],
        observation_start: str | None = None,
        observation_end: str | None = None,
    ) -> dict[str, dict[str, Any]]:
        """Get data for multiple series.
        
        Args:
            series_ids: List of FRED series IDs.
            observation_start: Start date (YYYY-MM-DD).
            observation_end: End date (YYYY-MM-DD).
            
        Returns:
            Dictionary mapping series IDs to their data.
        """
        logger.debug("fred_get_multiple_series", series_ids=series_ids)
        
        results = {}
        
        for series_id in series_ids:
            try:
                info = await self.get_series_info(series_id)
                data = await self.get_series_data(
                    series_id,
                    observation_start=observation_start,
                    observation_end=observation_end,
                )
                results[series_id] = {
                    "info": info,
                    "data": data,
                }
            except Exception as e:
                logger.warning("fred_series_fetch_failed", series_id=series_id, error=str(e))
                results[series_id] = {"error": str(e)}
        
        return results

    # Predefined common economic indicators
    COMMON_INDICATORS = {
        "GDP": "Gross Domestic Product",
        "GDPC1": "Real Gross Domestic Product",
        "UNRATE": "Unemployment Rate",
        "CPIAUCSL": "Consumer Price Index",
        "FEDFUNDS": "Federal Funds Rate",
        "T10Y2Y": "10-Year Treasury Constant Maturity Minus 2-Year",
        "T10YIE": "10-Year Breakeven Inflation Rate",
        "DCOILWTICO": "Crude Oil Prices: West Texas Intermediate",
        "DEXUSEU": "U.S. / Euro Foreign Exchange Rate",
        "DEXCHUS": "China / U.S. Foreign Exchange Rate",
        "VIXCLS": "CBOE Volatility Index",
        "UMCSENT": "University of Michigan: Consumer Sentiment",
        "HOUST": "Housing Starts",
        "PAYEMS": "Total Nonfarm Payrolls",
        "INDPRO": "Industrial Production Index",
        "RSXFS": "Advance Retail Sales",
        "PCE": "Personal Consumption Expenditures",
        "PSAVERT": "Personal Saving Rate",
        "M2SL": "M2 Money Stock",
        "BAMLH0A0HYM2": "ICE BofA US High Yield Index Option-Adjusted Spread",
    }

    async def get_common_indicators(self) -> dict[str, dict[str, Any]]:
        """Get data for common economic indicators.
        
        Returns:
            Dictionary of common indicators with their latest values.
        """
        logger.debug("fred_get_common_indicators")
        
        # Get last 2 years of data for context
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d")
        
        results = {}
        
        for series_id, description in self.COMMON_INDICATORS.items():
            try:
                info = await self.get_series_info(series_id)
                data = await self.get_series_data(
                    series_id,
                    observation_start=start_date,
                    observation_end=end_date,
                    limit=100,
                )
                
                observations = data.get("observations", [])
                latest = observations[0] if observations else None
                previous = observations[1] if len(observations) > 1 else None
                
                results[series_id] = {
                    "name": description,
                    "info": info,
                    "latest_value": latest.get("value") if latest else None,
                    "latest_date": latest.get("date") if latest else None,
                    "previous_value": previous.get("value") if previous else None,
                    "previous_date": previous.get("date") if previous else None,
                    "recent_data": observations[:12],  # Last 12 observations
                }
            except Exception as e:
                logger.warning("fred_indicator_fetch_failed", series_id=series_id, error=str(e))
                results[series_id] = {
                    "name": description,
                    "error": str(e),
                }
        
        return results


# Global client instance
fred_client = FREDClient()
