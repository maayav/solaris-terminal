"""Rate limiter implementation for external API rate limiting."""

import asyncio
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any

import structlog

from app.config import settings

logger = structlog.get_logger()


class RateLimitStrategy(Enum):
    """Rate limiting strategies."""

    TOKEN_BUCKET = "token_bucket"
    SLIDING_WINDOW = "sliding_window"


@dataclass
class RateLimitConfig:
    """Rate limiter configuration."""

    calls: int
    period: int  # seconds
    strategy: RateLimitStrategy = RateLimitStrategy.TOKEN_BUCKET


class RateLimiter:
    """Token bucket rate limiter for external API calls.
    
    Example:
        limiter = RateLimiter(
            name="finnhub",
            calls=60,
            period=60  # 60 calls per minute
        )
        
        async def fetch_data():
            await limiter.acquire()
            return await api.call()
    """

    def __init__(
        self,
        name: str,
        calls: int | None = None,
        period: int | None = None,
        strategy: RateLimitStrategy = RateLimitStrategy.TOKEN_BUCKET,
    ) -> None:
        """Initialize rate limiter.
        
        Args:
            name: Rate limiter identifier.
            calls: Number of calls allowed in period.
            period: Time period in seconds.
            strategy: Rate limiting strategy.
        """
        self.name = name
        self.calls = calls or settings.rate_limiter.default_calls
        self.period = period or settings.rate_limiter.default_period
        self.strategy = strategy

        self._tokens = float(self.calls)
        self._last_update = time.time()
        self._lock = asyncio.Lock()
        self._request_times: list[float] = []

    async def acquire(self) -> bool:
        """Acquire a token to make an API call.
        
        Returns:
            True if token acquired, False if rate limited.
        """
        async with self._lock:
            now = time.time()
            
            if self.strategy == RateLimitStrategy.TOKEN_BUCKET:
                return await self._acquire_token_bucket(now)
            else:
                return await self._acquire_sliding_window(now)

    async def _acquire_token_bucket(self, now: float) -> bool:
        """Token bucket algorithm.
        
        Args:
            now: Current timestamp.
            
        Returns:
            True if token acquired.
        """
        # Replenish tokens based on elapsed time
        elapsed = now - self._last_update
        tokens_to_add = elapsed / self.period * self.calls
        self._tokens = min(float(self.calls), self._tokens + tokens_to_add)
        self._last_update = now

        if self._tokens >= 1:
            self._tokens -= 1
            # Clamp to zero to avoid floating point precision issues
            if self._tokens < 1e-9:
                self._tokens = 0.0
            return True
        return False

    async def _acquire_sliding_window(self, now: float) -> bool:
        """Sliding window algorithm.
        
        Args:
            now: Current timestamp.
            
        Returns:
            True if request allowed.
        """
        # Remove old requests outside the window
        cutoff = now - self.period
        self._request_times = [t for t in self._request_times if t > cutoff]

        if len(self._request_times) < self.calls:
            self._request_times.append(now)
            return True
        return False

    async def wait_for_token(self, timeout: float | None = None) -> bool:
        """Wait until a token is available.
        
        Args:
            timeout: Maximum time to wait in seconds.
            
        Returns:
            True if token acquired, False if timeout.
        """
        start_time = time.time()
        
        while True:
            if await self.acquire():
                return True
            
            if timeout and (time.time() - start_time) > timeout:
                logger.warning(
                    "rate_limiter_timeout",
                    name=self.name,
                    timeout=timeout,
                )
                return False
            
            # Wait a bit before retrying
            await asyncio.sleep(0.1)

    def get_metrics(self) -> dict[str, Any]:
        """Get rate limiter metrics.
        
        Returns:
            Dictionary with current state.
        """
        return {
            "name": self.name,
            "calls": self.calls,
            "period": self.period,
            "strategy": self.strategy.value,
            "tokens_available": self._tokens if self.strategy == RateLimitStrategy.TOKEN_BUCKET else None,
            "requests_in_window": len(self._request_times) if self.strategy == RateLimitStrategy.SLIDING_WINDOW else None,
        }


class RateLimiterRegistry:
    """Registry for managing multiple rate limiters."""

    def __init__(self) -> None:
        """Initialize registry."""
        self._limiters: dict[str, RateLimiter] = {}

    def get(
        self,
        name: str,
        calls: int | None = None,
        period: int | None = None,
    ) -> RateLimiter:
        """Get or create rate limiter.
        
        Args:
            name: Rate limiter name.
            calls: Number of calls allowed.
            period: Time period in seconds.
            
        Returns:
            Rate limiter instance.
        """
        if name not in self._limiters:
            self._limiters[name] = RateLimiter(
                name=name,
                calls=calls,
                period=period,
            )
        return self._limiters[name]

    def get_metrics(self) -> dict[str, dict[str, Any]]:
        """Get metrics for all rate limiters.
        
        Returns:
            Dictionary of metrics by name.
        """
        return {name: rl.get_metrics() for name, rl in self._limiters.items()}


# Pre-configured rate limiters for external APIs
def get_finnhub_limiter() -> RateLimiter:
    """Get Finnhub rate limiter (60 calls/minute)."""
    return RateLimiterRegistry().get(
        name="finnhub",
        calls=settings.finnhub.rate_limit_per_minute,
        period=60,
    )


def get_alpha_vantage_limiter() -> RateLimiter:
    """Get Alpha Vantage rate limiter (5 calls/minute)."""
    return RateLimiterRegistry().get(
        name="alpha_vantage",
        calls=settings.alpha_vantage.rate_limit_per_minute,
        period=60,
    )


def get_fred_limiter() -> RateLimiter:
    """Get FRED rate limiter (120 calls/day)."""
    return RateLimiterRegistry().get(
        name="fred",
        calls=settings.fred.rate_limit_per_day,
        period=86400,  # 24 hours
    )


# Global registry instance
rate_limiter_registry = RateLimiterRegistry()
