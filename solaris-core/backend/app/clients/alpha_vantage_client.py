"""Alpha Vantage client for historical equities and technical indicators."""

import asyncio
from datetime import datetime, timedelta
from typing import Any

import httpx
import structlog

from app.config import settings
from app.core.circuit_breaker import CircuitBreaker, circuit_breaker_registry
from app.core.rate_limiter import RateLimiter, rate_limiter_registry

logger = structlog.get_logger()


class AlphaVantageClient:
    """Client for accessing Alpha Vantage API.
    
    Provides methods to fetch:
    - Historical time series data (intraday, daily, weekly, monthly)
    - Technical indicators (SMA, EMA, RSI, MACD, etc.)
    - Fundamental data (company overview, earnings, etc.)
    - Forex and cryptocurrency data
    
    Uses rate limiting (5 calls/minute for free tier) and circuit breaker
    for resilience.
    """

    _instance: "AlphaVantageClient | None" = None
    _lock = asyncio.Lock()

    def __new__(cls) -> "AlphaVantageClient":
        """Singleton pattern to ensure single client instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize Alpha Vantage client."""
        if hasattr(self, "_initialized"):
            return

        self._config = settings.alpha_vantage
        self._client: httpx.AsyncClient | None = None
        
        # Circuit breaker for resilience
        self._circuit_breaker = circuit_breaker_registry.get("alpha_vantage")
        
        # Rate limiter - Alpha Vantage free tier: 5 calls/minute
        self._rate_limiter = rate_limiter_registry.get(
            name="alpha_vantage",
            calls=self._config.rate_limit_per_minute,
            period=60,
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

        logger.info("alpha_vantage_client_connected")

    async def disconnect(self) -> None:
        """Close HTTP client connection."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info("alpha_vantage_client_disconnected")

    async def _make_request(self, params: dict[str, Any]) -> dict[str, Any]:
        """Make authenticated request to Alpha Vantage API.
        
        Args:
            params: Query parameters including function and symbol.
            
        Returns:
            JSON response data.
            
        Raises:
            httpx.HTTPError: On HTTP errors.
        """
        if not self._client:
            await self.connect()

        # Add API key
        params["apikey"] = self._config.api_key.get_secret_value() if self._config.api_key else "demo"

        # Acquire rate limit token
        if not await self._rate_limiter.acquire():
            logger.warning("alpha_vantage_rate_limit_exceeded", function=params.get("function"))
            raise Exception("Rate limit exceeded for Alpha Vantage API")

        async def _request():
            response = await self._client.get("", params=params)
            response.raise_for_status()
            data = response.json()
            
            # Check for API error messages
            if "Error Message" in data:
                raise ValueError(data["Error Message"])
            if "Note" in data:
                # API call frequency limit message
                raise ValueError(data["Note"])
            
            return data

        try:
            return await self._circuit_breaker.call(_request)
        except Exception as e:
            logger.error(
                "alpha_vantage_request_failed",
                function=params.get("function"),
                symbol=params.get("symbol"),
                error=str(e),
            )
            raise

    async def get_intraday(
        self,
        symbol: str,
        interval: str = "5min",
        outputsize: str = "compact",
        adjusted: bool = True,
    ) -> dict[str, Any]:
        """Get intraday time series data.
        
        Args:
            symbol: Stock symbol.
            interval: Time interval (1min, 5min, 15min, 30min, 60min).
            outputsize: Data size (compact=latest 100, full=all).
            adjusted: Whether to return adjusted prices.
            
        Returns:
            Intraday time series data.
        """
        logger.debug(
            "alpha_vantage_get_intraday",
            symbol=symbol,
            interval=interval,
        )
        
        params = {
            "function": "TIME_SERIES_INTRADAY",
            "symbol": symbol.upper(),
            "interval": interval,
            "outputsize": outputsize,
        }
        
        if not adjusted:
            params["adjusted"] = "false"
        
        data = await self._make_request(params)
        
        time_series_key = f"Time Series ({interval})"
        time_series = data.get(time_series_key, {})
        
        return {
            "symbol": symbol.upper(),
            "interval": interval,
            "metadata": data.get("Meta Data", {}),
            "data": [
                {
                    "timestamp": timestamp,
                    "open": float(values.get("1. open", 0)),
                    "high": float(values.get("2. high", 0)),
                    "low": float(values.get("3. low", 0)),
                    "close": float(values.get("4. close", 0)),
                    "volume": int(values.get("5. volume", 0)),
                }
                for timestamp, values in sorted(time_series.items(), reverse=True)
            ],
        }

    async def get_daily(
        self,
        symbol: str,
        outputsize: str = "compact",
        adjusted: bool = True,
    ) -> dict[str, Any]:
        """Get daily time series data.
        
        Args:
            symbol: Stock symbol.
            outputsize: Data size (compact=latest 100, full=20+ years).
            adjusted: Whether to return adjusted prices.
            
        Returns:
            Daily time series data.
        """
        logger.debug("alpha_vantage_get_daily", symbol=symbol)
        
        function = "TIME_SERIES_DAILY_ADJUSTED" if adjusted else "TIME_SERIES_DAILY"
        
        params = {
            "function": function,
            "symbol": symbol.upper(),
            "outputsize": outputsize,
        }
        
        data = await self._make_request(params)
        
        time_series_key = "Time Series (Daily)"
        time_series = data.get(time_series_key, {})
        
        return {
            "symbol": symbol.upper(),
            "interval": "1d",
            "metadata": data.get("Meta Data", {}),
            "data": [
                {
                    "timestamp": timestamp,
                    "open": float(values.get("1. open", 0)),
                    "high": float(values.get("2. high", 0)),
                    "low": float(values.get("3. low", 0)),
                    "close": float(values.get("4. close", 0)),
                    "adjusted_close": float(values.get("5. adjusted close", values.get("4. close", 0))),
                    "volume": int(values.get("6. volume", 0)),
                    "dividend": float(values.get("7. dividend amount", 0)),
                    "split_coefficient": float(values.get("8. split coefficient", 1)),
                }
                for timestamp, values in sorted(time_series.items(), reverse=True)
            ],
        }

    async def get_technical_indicator(
        self,
        symbol: str,
        indicator: str,
        interval: str = "daily",
        time_period: int = 14,
        series_type: str = "close",
    ) -> dict[str, Any]:
        """Get technical indicator data.
        
        Args:
            symbol: Stock symbol.
            indicator: Indicator type (SMA, EMA, RSI, MACD, etc.).
            interval: Time interval (1min, 5min, 15min, 30min, 60min, daily, weekly, monthly).
            time_period: Number of periods for calculation.
            series_type: Price type (close, open, high, low).
            
        Returns:
            Technical indicator data.
        """
        logger.debug(
            "alpha_vantage_get_technical_indicator",
            symbol=symbol,
            indicator=indicator,
        )
        
        params = {
            "function": indicator.upper(),
            "symbol": symbol.upper(),
            "interval": interval,
            "time_period": time_period,
            "series_type": series_type,
        }
        
        data = await self._make_request(params)
        
        # Extract technical analysis data
        tech_key = f"Technical Analysis: {indicator.upper()}"
        tech_data = data.get(tech_key, {})
        
        return {
            "symbol": symbol.upper(),
            "indicator": indicator.upper(),
            "interval": interval,
            "time_period": time_period,
            "metadata": data.get("Meta Data", {}),
            "data": [
                {
                    "timestamp": timestamp,
                    "value": float(list(values.values())[0]) if values else None,
                }
                for timestamp, values in sorted(tech_data.items(), reverse=True)
            ],
        }

    async def get_company_overview(self, symbol: str) -> dict[str, Any]:
        """Get company overview and fundamental data.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            Company overview data.
        """
        logger.debug("alpha_vantage_get_company_overview", symbol=symbol)
        
        params = {
            "function": "OVERVIEW",
            "symbol": symbol.upper(),
        }
        
        data = await self._make_request(params)
        
        return {
            "symbol": data.get("Symbol"),
            "name": data.get("Name"),
            "description": data.get("Description"),
            "exchange": data.get("Exchange"),
            "currency": data.get("Currency"),
            "country": data.get("Country"),
            "sector": data.get("Sector"),
            "industry": data.get("Industry"),
            "market_cap": int(data.get("MarketCapitalization", 0)) if data.get("MarketCapitalization") else None,
            "pe_ratio": float(data.get("PERatio", 0)) if data.get("PERatio") else None,
            "peg_ratio": float(data.get("PEGRatio", 0)) if data.get("PEGRatio") else None,
            "book_value": float(data.get("BookValue", 0)) if data.get("BookValue") else None,
            "dividend_yield": float(data.get("DividendYield", 0)) if data.get("DividendYield") else None,
            "eps": float(data.get("EPS", 0)) if data.get("EPS") else None,
            "revenue_ttm": data.get("RevenueTTM"),
            "gross_profit_ttm": data.get("GrossProfitTTM"),
            "52_week_high": float(data.get("52WeekHigh", 0)) if data.get("52WeekHigh") else None,
            "52_week_low": float(data.get("52WeekLow", 0)) if data.get("52WeekLow") else None,
            "50_day_moving_average": float(data.get("50DayMovingAverage", 0)) if data.get("50DayMovingAverage") else None,
            "200_day_moving_average": float(data.get("200DayMovingAverage", 0)) if data.get("200DayMovingAverage") else None,
        }

    async def get_earnings(self, symbol: str) -> dict[str, Any]:
        """Get company earnings data.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            Earnings data including quarterly and annual reports.
        """
        logger.debug("alpha_vantage_get_earnings", symbol=symbol)
        
        params = {
            "function": "EARNINGS",
            "symbol": symbol.upper(),
        }
        
        data = await self._make_request(params)
        
        return {
            "symbol": data.get("symbol"),
            "quarterly": [
                {
                    "fiscal_date_ending": item.get("fiscalDateEnding"),
                    "reported_date": item.get("reportedDate"),
                    "reported_eps": float(item.get("reportedEPS", 0)) if item.get("reportedEPS") else None,
                    "estimated_eps": float(item.get("estimatedEPS", 0)) if item.get("estimatedEPS") else None,
                    "surprise": float(item.get("surprise", 0)) if item.get("surprise") else None,
                    "surprise_percentage": float(item.get("surprisePercentage", 0)) if item.get("surprisePercentage") else None,
                }
                for item in data.get("quarterlyEarnings", [])
            ],
            "annual": [
                {
                    "fiscal_date_ending": item.get("fiscalDateEnding"),
                    "reported_eps": float(item.get("reportedEPS", 0)) if item.get("reportedEPS") else None,
                }
                for item in data.get("annualEarnings", [])
            ],
        }

    async def get_news_sentiment(self, symbol: str) -> dict[str, Any]:
        """Get news sentiment data.
        
        Args:
            symbol: Stock symbol.
            
        Returns:
            News sentiment analysis.
        """
        logger.debug("alpha_vantage_get_news_sentiment", symbol=symbol)
        
        params = {
            "function": "NEWS_SENTIMENT",
            "tickers": symbol.upper(),
        }
        
        data = await self._make_request(params)
        
        return {
            "symbol": symbol.upper(),
            "sentiment_score": data.get("sentiment_score"),
            "relevance_score": data.get("relevance_score"),
            "feed": [
                {
                    "title": item.get("title"),
                    "url": item.get("url"),
                    "time_published": item.get("time_published"),
                    "authors": item.get("authors", []),
                    "summary": item.get("summary"),
                    "banner_image": item.get("banner_image"),
                    "source": item.get("source"),
                    "category_within_source": item.get("category_within_source"),
                    "source_domain": item.get("source_domain"),
                    "overall_sentiment_score": item.get("overall_sentiment_score"),
                    "overall_sentiment_label": item.get("overall_sentiment_label"),
                }
                for item in data.get("feed", [])
            ],
        }

    async def get_crypto_daily(self, symbol: str, market: str = "USD") -> dict[str, Any]:
        """Get cryptocurrency daily data.
        
        Args:
            symbol: Cryptocurrency symbol (e.g., "BTC", "ETH").
            market: Market currency (e.g., "USD", "EUR").
            
        Returns:
            Daily cryptocurrency data.
        """
        logger.debug("alpha_vantage_get_crypto_daily", symbol=symbol, market=market)
        
        params = {
            "function": "DIGITAL_CURRENCY_DAILY",
            "symbol": symbol.upper(),
            "market": market.upper(),
        }
        
        data = await self._make_request(params)
        
        time_series_key = f"Time Series (Digital Currency Daily)"
        time_series = data.get(time_series_key, {})
        
        return {
            "symbol": symbol.upper(),
            "market": market.upper(),
            "metadata": data.get("Meta Data", {}),
            "data": [
                {
                    "timestamp": timestamp,
                    "open": float(values.get(f"1a. open ({market})", 0)),
                    "high": float(values.get(f"2a. high ({market})", 0)),
                    "low": float(values.get(f"3a. low ({market})", 0)),
                    "close": float(values.get(f"4a. close ({market})", 0)),
                    "volume": float(values.get("5. volume", 0)),
                    "market_cap": float(values.get("6. market cap (USD)", 0)),
                }
                for timestamp, values in sorted(time_series.items(), reverse=True)
            ],
        }


# Global client instance
alpha_vantage_client = AlphaVantageClient()
