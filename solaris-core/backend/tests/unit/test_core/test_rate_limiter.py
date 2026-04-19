"""Unit tests for Rate Limiter implementation."""

import asyncio
from unittest.mock import AsyncMock

import pytest

from app.core.rate_limiter import (
    RateLimiter,
    RateLimiterRegistry,
    RateLimitStrategy,
)


@pytest.mark.unit
class TestRateLimiterTokenBucket:
    """Test suite for RateLimiter with token bucket strategy."""
    
    @pytest.fixture
    def token_limiter(self) -> RateLimiter:
        """Create a token bucket rate limiter."""
        return RateLimiter(
            name="test_token",
            calls=10,
            period=60,
            strategy=RateLimitStrategy.TOKEN_BUCKET,
        )
    
    async def test_initial_token_count(self, token_limiter: RateLimiter) -> None:
        """Test that limiter starts with full token bucket."""
        assert token_limiter._tokens == 10.0
        assert token_limiter.calls == 10
        assert token_limiter.period == 60
    
    async def test_acquire_consumes_token(self, token_limiter: RateLimiter) -> None:
        """Test that acquire consumes a token."""
        result = await token_limiter.acquire()
        
        assert result is True
        assert token_limiter._tokens == 9.0
    
    async def test_acquire_returns_false_when_empty(self, token_limiter: RateLimiter) -> None:
        """Test that acquire returns False when no tokens available."""
        # Consume all tokens
        for _ in range(10):
            await token_limiter.acquire()
        
        # Token count may have tiny floating point residue, check it's effectively zero
        assert token_limiter._tokens < 0.001
        
        # Next acquire should fail
        result = await token_limiter.acquire()
        assert result is False
    
    async def test_tokens_replenish_over_time(self, token_limiter: RateLimiter) -> None:
        """Test that tokens replenish based on elapsed time."""
        # Consume some tokens
        for _ in range(5):
            await token_limiter.acquire()
        
        # Token count may have tiny floating point residue
        assert 4.99 < token_limiter._tokens < 5.01
        
        # Wait for some time (simulate time passing)
        token_limiter._last_update -= 30  # 30 seconds ago
        
        # Acquire should replenish tokens
        result = await token_limiter.acquire()
        assert result is True
        # Should have added ~5 tokens (30/60 * 10)
        assert token_limiter._tokens > 4.0
    
    async def test_token_bucket_does_not_exceed_max(self, token_limiter: RateLimiter) -> None:
        """Test that token bucket doesn't exceed max tokens."""
        # Set last update far in the past
        token_limiter._last_update -= 600  # 10 minutes ago
        
        # Acquire should not exceed max
        await token_limiter.acquire()
        
        assert token_limiter._tokens <= 9.0  # 10 - 1 consumed
    
    async def test_concurrent_acquire(self, token_limiter: RateLimiter) -> None:
        """Test concurrent acquire operations."""
        async def acquire_token() -> bool:
            return await token_limiter.acquire()
        
        # Try to acquire more tokens than available concurrently
        tasks = [acquire_token() for _ in range(15)]
        results = await asyncio.gather(*tasks)
        
        # Should have exactly 10 successful acquisitions
        assert sum(results) == 10
        # Token count may have tiny floating point residue
        assert token_limiter._tokens < 0.001


@pytest.mark.unit
class TestRateLimiterSlidingWindow:
    """Test suite for RateLimiter with sliding window strategy."""
    
    @pytest.fixture
    def window_limiter(self) -> RateLimiter:
        """Create a sliding window rate limiter."""
        return RateLimiter(
            name="test_window",
            calls=5,
            period=60,
            strategy=RateLimitStrategy.SLIDING_WINDOW,
        )
    
    async def test_initial_window_empty(self, window_limiter: RateLimiter) -> None:
        """Test that sliding window starts empty."""
        assert window_limiter._request_times == []
    
    async def test_acquire_adds_timestamp(self, window_limiter: RateLimiter) -> None:
        """Test that acquire adds request timestamp."""
        result = await window_limiter.acquire()
        
        assert result is True
        assert len(window_limiter._request_times) == 1
    
    async def test_acquire_returns_false_when_window_full(
        self, window_limiter: RateLimiter
    ) -> None:
        """Test that acquire returns False when window is full."""
        # Fill the window
        for _ in range(5):
            await window_limiter.acquire()
        
        assert len(window_limiter._request_times) == 5
        
        # Next acquire should fail
        result = await window_limiter.acquire()
        assert result is False
    
    async def test_old_requests_removed_from_window(self, window_limiter: RateLimiter) -> None:
        """Test that old requests are removed from window."""
        import time
        
        # Add some requests
        for _ in range(3):
            await window_limiter.acquire()
        
        # Manually set request times to be old
        old_time = time.time() - 120  # 2 minutes ago
        window_limiter._request_times = [old_time] * 3
        
        # New acquire should work and clean old requests
        result = await window_limiter.acquire()
        assert result is True
        assert len(window_limiter._request_times) == 1  # Only the new one
    
    async def test_mixed_requests_in_window(self, window_limiter: RateLimiter) -> None:
        """Test window with mix of old and new requests."""
        import time
        
        # Add a mix of old and recent requests
        old_time = time.time() - 120
        recent_time = time.time() - 10
        window_limiter._request_times = [old_time, recent_time, recent_time]
        
        # Should be able to acquire (old one removed, 2 recent remain)
        result = await window_limiter.acquire()
        assert result is True
        # Should have 3 requests (2 recent + 1 new)
        assert len(window_limiter._request_times) == 3


@pytest.mark.unit
class TestRateLimiterWaitForToken:
    """Test wait_for_token functionality."""
    
    async def test_wait_for_token_succeeds(self) -> None:
        """Test that wait_for_token eventually succeeds."""
        limiter = RateLimiter(
            name="test_wait",
            calls=1,
            period=0.1,  # Fast replenishment for testing
            strategy=RateLimitStrategy.TOKEN_BUCKET,
        )
        
        # Consume the token
        await limiter.acquire()
        
        # Wait should eventually succeed
        result = await limiter.wait_for_token(timeout=1.0)
        assert result is True
    
    async def test_wait_for_token_times_out(self) -> None:
        """Test that wait_for_token respects timeout."""
        limiter = RateLimiter(
            name="test_timeout",
            calls=1,
            period=60,  # Slow replenishment
            strategy=RateLimitStrategy.TOKEN_BUCKET,
        )
        
        # Consume the token
        await limiter.acquire()
        
        # Wait with short timeout should fail
        start = asyncio.get_event_loop().time()
        result = await limiter.wait_for_token(timeout=0.1)
        elapsed = asyncio.get_event_loop().time() - start
        
        assert result is False
        assert elapsed < 0.2  # Should timeout quickly


@pytest.mark.unit
class TestRateLimiterMetrics:
    """Test rate limiter metrics."""
    
    async def test_token_bucket_metrics(self) -> None:
        """Test metrics for token bucket strategy."""
        limiter = RateLimiter(
            name="metrics_test",
            calls=10,
            period=60,
            strategy=RateLimitStrategy.TOKEN_BUCKET,
        )
        
        # Consume some tokens
        for _ in range(3):
            await limiter.acquire()
        
        metrics = limiter.get_metrics()
        
        assert metrics["name"] == "metrics_test"
        assert metrics["calls"] == 10
        assert metrics["period"] == 60
        assert metrics["strategy"] == "token_bucket"
        # Token count may have tiny floating point residue
        assert 6.99 < metrics["tokens_available"] < 7.01
        assert metrics["requests_in_window"] is None
    
    async def test_sliding_window_metrics(self) -> None:
        """Test metrics for sliding window strategy."""
        limiter = RateLimiter(
            name="window_metrics_test",
            calls=5,
            period=60,
            strategy=RateLimitStrategy.SLIDING_WINDOW,
        )
        
        # Add some requests
        for _ in range(3):
            await limiter.acquire()
        
        metrics = limiter.get_metrics()
        
        assert metrics["name"] == "window_metrics_test"
        assert metrics["calls"] == 5
        assert metrics["period"] == 60
        assert metrics["strategy"] == "sliding_window"
        assert metrics["tokens_available"] is None
        assert metrics["requests_in_window"] == 3


@pytest.mark.unit
class TestRateLimiterRegistry:
    """Test RateLimiterRegistry."""
    
    @pytest.fixture
    def registry(self) -> RateLimiterRegistry:
        """Create a fresh registry."""
        return RateLimiterRegistry()
    
    def test_get_creates_new_limiter(self, registry: RateLimiterRegistry) -> None:
        """Test that get creates a new limiter if not exists."""
        limiter = registry.get("new_limiter", calls=10, period=60)
        
        assert limiter.name == "new_limiter"
        assert limiter.calls == 10
        assert limiter.period == 60
    
    def test_get_returns_existing_limiter(self, registry: RateLimiterRegistry) -> None:
        """Test that get returns existing limiter."""
        limiter1 = registry.get("shared_limiter", calls=10, period=60)
        limiter2 = registry.get("shared_limiter", calls=20, period=120)
        
        # Should return the same instance
        assert limiter1 is limiter2
        # Original settings should be preserved
        assert limiter2.calls == 10
    
    def test_get_metrics_all_limiters(self, registry: RateLimiterRegistry) -> None:
        """Test getting metrics for all limiters."""
        registry.get("limiter1", calls=10, period=60)
        registry.get("limiter2", calls=20, period=120)
        
        metrics = registry.get_metrics()
        
        assert "limiter1" in metrics
        assert "limiter2" in metrics
        assert metrics["limiter1"]["calls"] == 10
        assert metrics["limiter2"]["calls"] == 20


@pytest.mark.unit
class TestRateLimitStrategy:
    """Test RateLimitStrategy enum."""
    
    def test_strategy_values(self) -> None:
        """Test strategy enum values."""
        assert RateLimitStrategy.TOKEN_BUCKET.value == "token_bucket"
        assert RateLimitStrategy.SLIDING_WINDOW.value == "sliding_window"
    
    def test_default_strategy(self) -> None:
        """Test that token bucket is default."""
        limiter = RateLimiter(name="default_test")
        assert limiter.strategy == RateLimitStrategy.TOKEN_BUCKET


@pytest.mark.unit
class TestRateLimiterEdgeCases:
    """Test edge cases for RateLimiter."""
    
    async def test_single_call_limit(self) -> None:
        """Test rate limiter with single call limit."""
        limiter = RateLimiter(
            name="single",
            calls=1,
            period=60,
        )
        
        assert await limiter.acquire() is True
        assert await limiter.acquire() is False
    
    async def test_very_short_period(self) -> None:
        """Test rate limiter with very short period."""
        limiter = RateLimiter(
            name="fast",
            calls=100,
            period=1,  # 1 second
        )
        
        # Should handle rapid acquires
        results = [await limiter.acquire() for _ in range(100)]
        assert all(results)
    
    async def test_zero_tokens_edge_case(self) -> None:
        """Test behavior when tokens are exactly zero."""
        limiter = RateLimiter(
            name="zero_test",
            calls=10,
            period=60,
        )
        
        # Manually set tokens to zero
        limiter._tokens = 0.0
        
        assert await limiter.acquire() is False
