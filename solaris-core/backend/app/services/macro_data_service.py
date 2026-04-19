"""Macroeconomic data service for FRED data ingestion and normalization."""

from datetime import datetime, timedelta
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.fred_client import fred_client
from app.config import settings
from app.services.cache_service import CacheService

logger = structlog.get_logger()


class MacroDataService:
    """Service for macroeconomic data ingestion and normalization.
    
    Aggregates data from FRED (Federal Reserve Economic Data):
    - GDP, unemployment, inflation indicators
    - Interest rates and treasury yields
    - Economic activity indices
    - International trade and exchange rates
    
    Provides:
    - Unified data schema normalization
    - Multi-level caching
    - Rate limiting and error handling
    - Indicator categorization and metadata
    """

    # Economic indicator categories
    INDICATOR_CATEGORIES = {
        "growth": ["GDP", "GDPC1", "INDPRO", "PAYEMS"],
        "inflation": ["CPIAUCSL", "PCE", "T10YIE", "PPIACO"],
        "employment": ["UNRATE", "PAYEMS", "ICSA", "IC4WSA"],
        "monetary": ["FEDFUNDS", "M2SL", "WALCL"],
        "sentiment": ["UMCSENT", "VIXCLS"],
        "housing": ["HOUST", "MORTGAGE30US"],
        "trade": ["DEXUSEU", "DEXCHUS", "BOPGSTB"],
        "commodities": ["DCOILWTICO", "GOLDAMGBD228NLBM"],
    }

    def __init__(
        self,
        db: AsyncSession | None = None,
        cache: CacheService | None = None,
    ) -> None:
        """Initialize macro data service.
        
        Args:
            db: Database session (optional for cache-only operations).
            cache: Cache service for data caching.
        """
        self._db = db
        self._cache = cache
        self._fred = fred_client

    async def _get_cached_or_fetch(
        self,
        cache_key: str,
        fetch_func: callable,
        ttl: int | None = None,
    ) -> Any:
        """Get data from cache or fetch from source.
        
        Args:
            cache_key: Cache key.
            fetch_func: Function to fetch data if not cached.
            ttl: Cache TTL in seconds.
            
        Returns:
            Data from cache or fetched result.
        """
        if self._cache:
            cached = await self._cache.get(cache_key)
            if cached:
                logger.debug("macro_data_cache_hit", key=cache_key)
                return cached

        logger.debug("macro_data_cache_miss", key=cache_key)
        
        try:
            data = await fetch_func()
            
            if self._cache and data:
                await self._cache.set(cache_key, data, ttl=ttl)
            
            return data
        except Exception as e:
            logger.error("macro_data_fetch_failed", key=cache_key, error=str(e))
            raise

    async def get_indicator(
        self,
        series_id: str,
        start_date: str | None = None,
        end_date: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        """Get data for a specific economic indicator.
        
        Args:
            series_id: FRED series ID (e.g., "GDP", "UNRATE").
            start_date: Start date (YYYY-MM-DD).
            end_date: End date (YYYY-MM-DD).
            limit: Maximum number of observations.
            
        Returns:
            Indicator data in unified format.
        """
        cache_key = f"indicator:{series_id.upper()}:{start_date}:{end_date}:{limit}"
        
        async def _fetch():
            await self._fred.connect()
            
            info = await self._fred.get_series_info(series_id)
            data = await self._fred.get_series_data(
                series_id,
                observation_start=start_date,
                observation_end=end_date,
                limit=limit,
            )
            
            return self._normalize_indicator(info, data)
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.macro_ttl_seconds,
        )

    async def get_indicators(
        self,
        series_ids: list[str],
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict[str, dict[str, Any]]:
        """Get data for multiple indicators.
        
        Args:
            series_ids: List of FRED series IDs.
            start_date: Start date (YYYY-MM-DD).
            end_date: End date (YYYY-MM-DD).
            
        Returns:
            Dictionary of indicator data.
        """
        cache_key = f"indicators:{','.join(series_ids)}:{start_date}:{end_date}"
        
        async def _fetch():
            await self._fred.connect()
            
            results = await self._fred.get_multiple_series(
                series_ids,
                observation_start=start_date,
                observation_end=end_date,
            )
            
            # Normalize all results
            normalized = {}
            for series_id, result in results.items():
                if "error" in result:
                    normalized[series_id] = result
                else:
                    normalized[series_id] = self._normalize_indicator(
                        result.get("info", {}),
                        result.get("data", {}),
                    )
            
            return normalized
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.macro_ttl_seconds,
        )

    async def get_category_indicators(
        self,
        category: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict[str, dict[str, Any]]:
        """Get all indicators for a category.
        
        Args:
            category: Category name (growth, inflation, employment, etc.).
            start_date: Start date (YYYY-MM-DD).
            end_date: End date (YYYY-MM-DD).
            
        Returns:
            Dictionary of indicator data for the category.
        """
        series_ids = self.INDICATOR_CATEGORIES.get(category.lower(), [])
        
        if not series_ids:
            return {"error": f"Unknown category: {category}"}
        
        return await self.get_indicators(series_ids, start_date, end_date)

    async def get_dashboard(self) -> dict[str, Any]:
        """Get comprehensive macroeconomic dashboard.
        
        Returns:
            Dashboard with key indicators from all categories.
        """
        cache_key = "macro:dashboard"
        
        async def _fetch():
            await self._fred.connect()
            
            # Get key indicators from each category
            key_indicators = [
                "GDP",      # Economic growth
                "UNRATE",   # Unemployment
                "CPIAUCSL", # Inflation
                "FEDFUNDS", # Interest rates
                "T10Y2Y",   # Yield curve
                "UMCSENT",  # Consumer sentiment
            ]
            
            # Get last 2 years of data
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d")
            
            results = await self._fred.get_multiple_series(
                key_indicators,
                observation_start=start_date,
                observation_end=end_date,
            )
            
            dashboard = {
                "timestamp": datetime.now().isoformat(),
                "categories": {},
            }
            
            for series_id, result in results.items():
                if "error" not in result:
                    info = result.get("info", {})
                    data = result.get("data", {})
                    observations = data.get("observations", [])
                    
                    if observations:
                        latest = observations[0]
                        previous = observations[1] if len(observations) > 1 else None
                        
                        # Determine category
                        category = self._get_indicator_category(series_id)
                        
                        if category not in dashboard["categories"]:
                            dashboard["categories"][category] = []
                        
                        dashboard["categories"][category].append({
                            "id": series_id,
                            "name": info.get("title", series_id),
                            "units": info.get("units_short"),
                            "frequency": info.get("frequency_short"),
                            "latest_value": latest.get("value"),
                            "latest_date": latest.get("date"),
                            "previous_value": previous.get("value") if previous else None,
                            "previous_date": previous.get("date") if previous else None,
                            "change": self._calculate_change(
                                latest.get("value"),
                                previous.get("value"),
                            ),
                        })
            
            return dashboard
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=3600,  # 1 hour cache for dashboard
        )

    async def search_indicators(self, query: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search for economic indicators.
        
        Args:
            query: Search query.
            limit: Maximum number of results.
            
        Returns:
            List of matching indicators.
        """
        cache_key = f"indicator_search:{query.lower()}:{limit}"
        
        async def _fetch():
            await self._fred.connect()
            results = await self._fred.search_series(query, limit=limit)
            
            return [
                {
                    "id": item.get("id"),
                    "title": item.get("title"),
                    "frequency": item.get("frequency"),
                    "units": item.get("units"),
                    "seasonal_adjustment": item.get("seasonal_adjustment"),
                    "popularity": item.get("popularity"),
                }
                for item in results
            ]
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=86400,  # 24 hours for search results
        )

    async def get_indicator_metadata(self, series_id: str) -> dict[str, Any]:
        """Get metadata for an indicator.
        
        Args:
            series_id: FRED series ID.
            
        Returns:
            Indicator metadata.
        """
        cache_key = f"indicator_metadata:{series_id.upper()}"
        
        async def _fetch():
            await self._fred.connect()
            info = await self._fred.get_series_info(series_id)
            
            return {
                "id": info.get("id"),
                "title": info.get("title"),
                "observation_start": info.get("observation_start"),
                "observation_end": info.get("observation_end"),
                "frequency": info.get("frequency"),
                "frequency_short": info.get("frequency_short"),
                "units": info.get("units"),
                "units_short": info.get("units_short"),
                "seasonal_adjustment": info.get("seasonal_adjustment"),
                "seasonal_adjustment_short": info.get("seasonal_adjustment_short"),
                "last_updated": info.get("last_updated"),
                "popularity": info.get("popularity"),
                "notes": info.get("notes"),
                "category": self._get_indicator_category(series_id),
            }
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=86400,  # 24 hours for metadata
        )

    async def get_yield_curve(self) -> dict[str, Any]:
        """Get current yield curve data.
        
        Returns:
            Yield curve data with various maturities.
        """
        cache_key = "yield_curve"
        
        async def _fetch():
            await self._fred.connect()
            
            # Treasury yield series
            yield_series = [
                "DGS1MO",   # 1-Month
                "DGS3MO",   # 3-Month
                "DGS6MO",   # 6-Month
                "DGS1",     # 1-Year
                "DGS2",     # 2-Year
                "DGS5",     # 5-Year
                "DGS10",    # 10-Year
                "DGS30",    # 30-Year
            ]
            
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            
            results = await self._fred.get_multiple_series(
                yield_series,
                observation_start=start_date,
                observation_end=end_date,
            )
            
            yields = []
            for series_id, result in results.items():
                if "error" not in result:
                    data = result.get("data", {})
                    observations = data.get("observations", [])
                    
                    if observations:
                        latest = observations[0]
                        maturity = series_id.replace("DGS", "")
                        
                        yields.append({
                            "maturity": maturity,
                            "yield": latest.get("value"),
                            "date": latest.get("date"),
                        })
            
            # Sort by maturity
            maturity_order = {"1MO": 0, "3MO": 1, "6MO": 2, "1": 3, "2": 4, "5": 5, "10": 6, "30": 7}
            yields.sort(key=lambda x: maturity_order.get(x["maturity"], 99))
            
            # Calculate spread (10Y - 2Y)
            ten_year = next((y for y in yields if y["maturity"] == "10"), None)
            two_year = next((y for y in yields if y["maturity"] == "2"), None)
            spread = None
            
            if ten_year and two_year:
                spread = ten_year["yield"] - two_year["yield"] if ten_year["yield"] and two_year["yield"] else None
            
            return {
                "timestamp": datetime.now().isoformat(),
                "yields": yields,
                "spread_10y_2y": spread,
                "inverted": spread < 0 if spread is not None else None,
            }
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=3600,  # 1 hour cache
        )

    # Helper methods

    def _normalize_indicator(
        self,
        info: dict[str, Any],
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Normalize indicator data to unified schema.
        
        Args:
            info: Series metadata.
            data: Series observations.
            
        Returns:
            Normalized indicator data.
        """
        observations = data.get("observations", [])
        latest = observations[0] if observations else None
        previous = observations[1] if len(observations) > 1 else None
        
        return {
            "id": info.get("id"),
            "title": info.get("title"),
            "frequency": info.get("frequency"),
            "units": info.get("units"),
            "units_short": info.get("units_short"),
            "seasonal_adjustment": info.get("seasonal_adjustment"),
            "observation_start": info.get("observation_start"),
            "observation_end": info.get("observation_end"),
            "last_updated": info.get("last_updated"),
            "latest_value": latest.get("value") if latest else None,
            "latest_date": latest.get("date") if latest else None,
            "previous_value": previous.get("value") if previous else None,
            "previous_date": previous.get("date") if previous else None,
            "change": self._calculate_change(
                latest.get("value") if latest else None,
                previous.get("value") if previous else None,
            ),
            "observations": [
                {
                    "date": obs.get("date"),
                    "value": obs.get("value"),
                }
                for obs in observations
            ],
        }

    def _get_indicator_category(self, series_id: str) -> str:
        """Get category for an indicator.
        
        Args:
            series_id: FRED series ID.
            
        Returns:
            Category name.
        """
        for category, indicators in self.INDICATOR_CATEGORIES.items():
            if series_id.upper() in indicators:
                return category
        return "other"

    def _calculate_change(self, current: float | None, previous: float | None) -> dict[str, Any] | None:
        """Calculate change between two values.
        
        Args:
            current: Current value.
            previous: Previous value.
            
        Returns:
            Change information.
        """
        if current is None or previous is None:
            return None
        
        try:
            current_val = float(current)
            previous_val = float(previous)
            
            absolute_change = current_val - previous_val
            percent_change = (absolute_change / previous_val * 100) if previous_val != 0 else 0
            
            return {
                "absolute": round(absolute_change, 4),
                "percent": round(percent_change, 2),
                "direction": "up" if absolute_change > 0 else "down" if absolute_change < 0 else "unchanged",
            }
        except (ValueError, TypeError):
            return None
