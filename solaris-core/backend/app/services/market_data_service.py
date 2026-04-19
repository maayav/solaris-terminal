"""Market data service for unified financial data ingestion and normalization."""

import asyncio
from datetime import datetime, timedelta
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.alpha_vantage_client import alpha_vantage_client
from app.clients.finnhub_client import finnhub_client
from app.config import settings
from app.services.cache_service import CacheService

logger = structlog.get_logger()


class MarketDataService:
    """Service for unified market data ingestion and normalization.
    
    Aggregates data from multiple sources:
    - Finnhub: Real-time quotes, market news, indices
    - Alpha Vantage: Historical data, technical indicators, fundamentals
    
    Provides:
    - Unified data schema normalization
    - Multi-level caching (Redis + in-memory)
    - Rate limiting and error handling
    - Data freshness management
    """

    def __init__(
        self,
        db: AsyncSession | None = None,
        cache: CacheService | None = None,
    ) -> None:
        """Initialize market data service.
        
        Args:
            db: Database session (optional for cache-only operations).
            cache: Cache service for data caching.
        """
        self._db = db
        self._cache = cache
        self._finnhub = finnhub_client
        self._alpha_vantage = alpha_vantage_client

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
                logger.debug("market_data_cache_hit", key=cache_key)
                return cached

        logger.debug("market_data_cache_miss", key=cache_key)
        
        try:
            data = await fetch_func()
            
            if self._cache and data:
                await self._cache.set(cache_key, data, ttl=ttl)
            
            return data
        except Exception as e:
            logger.error("market_data_fetch_failed", key=cache_key, error=str(e))
            raise

    async def get_quote(self, symbol: str) -> dict[str, Any]:
        """Get unified quote data for a symbol.
        
        Combines real-time data from Finnhub with fundamental context.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            Unified quote data.
        """
        cache_key = f"quote:{symbol.upper()}"
        
        async def _fetch():
            await self._finnhub.connect()
            quote = await self._finnhub.get_quote(symbol)
            
            # Normalize to unified schema
            return self._normalize_quote(quote)
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.quote_ttl_seconds,
        )

    async def get_quotes(self, symbols: list[str]) -> list[dict[str, Any]]:
        """Get unified quotes for multiple symbols.
        
        Args:
            symbols: List of stock symbols.
            
        Returns:
            List of unified quote data.
        """
        logger.debug("market_data_get_quotes", symbol_count=len(symbols))
        
        tasks = [self.get_quote(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        quotes = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning("quote_fetch_failed", error=str(result))
            else:
                quotes.append(result)
        
        return quotes

    async def get_market_overview(self) -> dict[str, Any]:
        """Get comprehensive market overview.
        
        Returns:
            Market overview with indices, sectors, and key metrics.
        """
        cache_key = "market:overview"
        
        async def _fetch():
            await self._finnhub.connect()
            
            # Fetch market indices
            indices = await self._finnhub.get_market_indices()
            
            # Fetch general market news
            news = await self._finnhub.get_market_news("general", limit=10)
            
            # Normalize data
            return {
                "timestamp": datetime.now().isoformat(),
                "indices": [self._normalize_quote(idx) for idx in indices],
                "headlines": [self._normalize_news_item(item) for item in news[:5]],
                "market_status": "open",  # Could be enhanced with market hours check
            }
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=60,  # 1 minute cache for market overview
        )

    async def get_historical_data(
        self,
        symbol: str,
        interval: str = "1d",
        period: str = "1y",
    ) -> dict[str, Any]:
        """Get historical price data.
        
        Args:
            symbol: Stock symbol.
            interval: Time interval (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo).
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max).
            
        Returns:
            Historical price data in unified format.
        """
        cache_key = f"historical:{symbol.upper()}:{interval}:{period}"
        
        async def _fetch():
            await self._alpha_vantage.connect()
            
            # Map intervals to Alpha Vantage functions
            if interval in ["1m", "5m", "15m", "30m"]:
                av_interval = interval.replace("m", "min")
                data = await self._alpha_vantage.get_intraday(
                    symbol,
                    interval=av_interval,
                    outputsize="full" if period in ["1y", "2y", "5y", "10y", "max"] else "compact",
                )
            else:
                data = await self._alpha_vantage.get_daily(
                    symbol,
                    outputsize="full" if period in ["1y", "2y", "5y", "10y", "max"] else "compact",
                )
            
            return self._normalize_historical_data(data)
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.historical_ttl_seconds,
        )

    async def get_technical_indicators(
        self,
        symbol: str,
        indicators: list[str] | None = None,
    ) -> dict[str, Any]:
        """Get technical indicators for a symbol.
        
        Args:
            symbol: Stock symbol.
            indicators: List of indicators (SMA, EMA, RSI, MACD).
            
        Returns:
            Technical indicator data.
        """
        indicators = indicators or ["SMA", "EMA", "RSI", "MACD"]
        cache_key = f"technical:{symbol.upper()}:{','.join(indicators)}"
        
        async def _fetch():
            await self._alpha_vantage.connect()
            
            results = {}
            for indicator in indicators:
                try:
                    data = await self._alpha_vantage.get_technical_indicator(
                        symbol,
                        indicator=indicator,
                        interval="daily",
                        time_period=14,
                    )
                    results[indicator] = self._normalize_technical_data(data)
                except Exception as e:
                    logger.warning(
                        "technical_indicator_fetch_failed",
                        symbol=symbol,
                        indicator=indicator,
                        error=str(e),
                    )
                    results[indicator] = {"error": str(e)}
            
            return {
                "symbol": symbol.upper(),
                "indicators": results,
                "timestamp": datetime.now().isoformat(),
            }
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.technical_ttl_seconds,
        )

    async def get_company_fundamentals(self, symbol: str) -> dict[str, Any]:
        """Get company fundamental data.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            Company fundamentals in unified format.
        """
        cache_key = f"fundamentals:{symbol.upper()}"
        
        async def _fetch():
            await self._alpha_vantage.connect()
            
            overview = await self._alpha_vantage.get_company_overview(symbol)
            earnings = await self._alpha_vantage.get_earnings(symbol)
            
            return self._normalize_fundamentals(overview, earnings)
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=settings.cache.fundamental_ttl_seconds,
        )

    async def get_news(
        self,
        category: str = "general",
        symbols: list[str] | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Get market news.
        
        Args:
            category: News category (general, forex, crypto, merger).
            symbols: Optional list of symbols for company-specific news.
            limit: Maximum number of news items.
            
        Returns:
            List of news items in unified format.
        """
        cache_key = f"news:{category}:{','.join(symbols or [])}:{limit}"
        
        async def _fetch():
            await self._finnhub.connect()
            
            if symbols:
                # Get company-specific news for first symbol
                from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
                to_date = datetime.now().strftime("%Y-%m-%d")
                news = await self._finnhub.get_company_news(symbols[0], from_date, to_date)
            else:
                news = await self._finnhub.get_market_news(category, limit=limit)
            
            return [self._normalize_news_item(item) for item in news[:limit]]
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=300,  # 5 minutes for news
        )

    async def search_instruments(self, query: str) -> list[dict[str, Any]]:
        """Search for financial instruments.
        
        Args:
            query: Search query.
            
        Returns:
            List of matching instruments.
        """
        cache_key = f"search:{query.lower()}"
        
        async def _fetch():
            await self._finnhub.connect()
            results = await self._finnhub.search_symbols(query)
            
            return [
                {
                    "symbol": item.get("symbol"),
                    "name": item.get("name"),
                    "type": item.get("type"),
                    "exchange": None,  # Finnhub doesn't provide exchange in search
                }
                for item in results
            ]
        
        return await self._get_cached_or_fetch(
            cache_key,
            _fetch,
            ttl=3600,  # 1 hour for search results
        )

    # Normalization methods

    def _normalize_quote(self, data: dict[str, Any]) -> dict[str, Any]:
        """Normalize quote data to unified schema.
        
        Args:
            data: Raw quote data.
            
        Returns:
            Normalized quote data.
        """
        return {
            "symbol": data.get("symbol"),
            "name": data.get("name"),
            "price": data.get("current_price") or data.get("price") or data.get("c"),
            "change": data.get("change") or data.get("d"),
            "change_percent": data.get("change_percent") or data.get("dp"),
            "open": data.get("open") or data.get("o"),
            "high": data.get("high") or data.get("h"),
            "low": data.get("low") or data.get("l"),
            "previous_close": data.get("previous_close") or data.get("pc"),
            "volume": data.get("volume"),
            "timestamp": data.get("timestamp") or datetime.now().isoformat(),
            "currency": data.get("currency", "USD"),
            "market_cap": data.get("market_cap"),
        }

    def _normalize_historical_data(self, data: dict[str, Any]) -> dict[str, Any]:
        """Normalize historical data to unified schema.
        
        Args:
            data: Raw historical data.
            
        Returns:
            Normalized historical data.
        """
        return {
            "symbol": data.get("symbol"),
            "interval": data.get("interval"),
            "metadata": data.get("metadata"),
            "data": [
                {
                    "timestamp": item.get("timestamp"),
                    "open": item.get("open"),
                    "high": item.get("high"),
                    "low": item.get("low"),
                    "close": item.get("close"),
                    "volume": item.get("volume"),
                    "adjusted_close": item.get("adjusted_close"),
                }
                for item in data.get("data", [])
            ],
        }

    def _normalize_technical_data(self, data: dict[str, Any]) -> dict[str, Any]:
        """Normalize technical indicator data to unified schema.
        
        Args:
            data: Raw technical data.
            
        Returns:
            Normalized technical data.
        """
        return {
            "indicator": data.get("indicator"),
            "interval": data.get("interval"),
            "time_period": data.get("time_period"),
            "data": [
                {
                    "timestamp": item.get("timestamp"),
                    "value": item.get("value"),
                }
                for item in data.get("data", [])
            ],
        }

    def _normalize_fundamentals(
        self,
        overview: dict[str, Any],
        earnings: dict[str, Any],
    ) -> dict[str, Any]:
        """Normalize fundamental data to unified schema.
        
        Args:
            overview: Company overview data.
            earnings: Earnings data.
            
        Returns:
            Normalized fundamental data.
        """
        return {
            "symbol": overview.get("symbol"),
            "name": overview.get("name"),
            "description": overview.get("description"),
            "exchange": overview.get("exchange"),
            "currency": overview.get("currency"),
            "country": overview.get("country"),
            "sector": overview.get("sector"),
            "industry": overview.get("industry"),
            "market_cap": overview.get("market_cap"),
            "pe_ratio": overview.get("pe_ratio"),
            "peg_ratio": overview.get("peg_ratio"),
            "book_value": overview.get("book_value"),
            "dividend_yield": overview.get("dividend_yield"),
            "eps": overview.get("eps"),
            "revenue_ttm": overview.get("revenue_ttm"),
            "52_week_high": overview.get("52_week_high"),
            "52_week_low": overview.get("52_week_low"),
            "50_day_ma": overview.get("50_day_moving_average"),
            "200_day_ma": overview.get("200_day_moving_average"),
            "earnings": earnings.get("quarterly", [])[:4],  # Last 4 quarters
        }

    def _normalize_news_item(self, item: dict[str, Any]) -> dict[str, Any]:
        """Normalize news item to unified schema.
        
        Args:
            item: Raw news item.
            
        Returns:
            Normalized news item.
        """
        return {
            "id": str(item.get("id")),
            "headline": item.get("headline") or item.get("title"),
            "summary": item.get("summary"),
            "source": item.get("source"),
            "url": item.get("url"),
            "image": item.get("image") or item.get("banner_image"),
            "timestamp": item.get("datetime") or item.get("time_published"),
            "category": item.get("category"),
        }
