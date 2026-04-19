"""Circuit Breaker pattern implementation for external API resilience."""

import asyncio
import time
from enum import Enum
from functools import wraps
from typing import Any, Callable, TypeVar

import structlog

from app.config import settings

logger = structlog.get_logger()

F = TypeVar("F", bound=Callable[..., Any])


class CircuitState(Enum):
    """Circuit breaker states."""

    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreakerError(Exception):
    """Exception raised when circuit breaker is open."""

    pass


class CircuitBreaker:
    """Circuit breaker for external API calls.
    
    Prevents cascading failures when external services are down.
    
    Example:
        breaker = CircuitBreaker(
            name="bigquery",
            failure_threshold=5,
            recovery_timeout=60
        )
        
        @breaker
        async def fetch_data():
            return await external_api.call()
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int | None = None,
        recovery_timeout: int | None = None,
        half_open_max_calls: int | None = None,
    ) -> None:
        """Initialize circuit breaker.
        
        Args:
            name: Circuit breaker identifier for logging.
            failure_threshold: Number of failures before opening circuit.
            recovery_timeout: Seconds to wait before trying half-open.
            half_open_max_calls: Max calls allowed in half-open state.
        """
        self.name = name
        self.failure_threshold = (
            failure_threshold or settings.circuit_breaker.failure_threshold
        )
        self.recovery_timeout = (
            recovery_timeout or settings.circuit_breaker.recovery_timeout
        )
        self.half_open_max_calls = (
            half_open_max_calls or settings.circuit_breaker.half_open_max_calls
        )

        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: float | None = None
        self._half_open_calls = 0
        self._lock = asyncio.Lock()

    @property
    def state(self) -> CircuitState:
        """Get current circuit state."""
        return self._state

    async def call(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        """Execute function with circuit breaker protection.
        
        Args:
            func: Async function to call.
            *args: Positional arguments.
            **kwargs: Keyword arguments.
            
        Returns:
            Function result.
            
        Raises:
            CircuitBreakerError: If circuit is open.
            Exception: Original exception from function.
        """
        async with self._lock:
            if self._state == CircuitState.OPEN:
                if self._should_attempt_reset():
                    self._state = CircuitState.HALF_OPEN
                    self._half_open_calls = 0
                    self._success_count = 0
                    logger.info(
                        "circuit_breaker_half_open",
                        name=self.name,
                    )
                else:
                    logger.warning(
                        "circuit_breaker_open",
                        name=self.name,
                        last_failure=self._last_failure_time,
                    )
                    raise CircuitBreakerError(
                        f"Circuit breaker '{self.name}' is OPEN"
                    )

            if self._state == CircuitState.HALF_OPEN:
                if self._half_open_calls >= self.half_open_max_calls:
                    logger.warning(
                        "circuit_breaker_half_open_limit",
                        name=self.name,
                    )
                    raise CircuitBreakerError(
                        f"Circuit breaker '{self.name}' half-open call limit reached"
                    )
                self._half_open_calls += 1

        # Execute outside lock to allow concurrent calls
        try:
            result = await func(*args, **kwargs)
            await self._on_success()
            return result
        except Exception as e:
            await self._on_failure()
            raise

    def __call__(self, func: F) -> F:
        """Decorator for circuit breaker protection.
        
        Args:
            func: Function to wrap.
            
        Returns:
            Wrapped function.
        """
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            return await self.call(func, *args, **kwargs)

        return wrapper  # type: ignore[return-value]

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to try half-open.
        
        Returns:
            True if should attempt reset.
        """
        if not self._last_failure_time:
            return True
        elapsed = time.time() - self._last_failure_time
        return elapsed >= self.recovery_timeout

    async def _on_success(self) -> None:
        """Handle successful call."""
        async with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._success_count += 1
                if self._success_count >= self.half_open_max_calls:
                    self._state = CircuitState.CLOSED
                    self._failure_count = 0
                    self._half_open_calls = 0
                    logger.info(
                        "circuit_breaker_closed",
                        name=self.name,
                    )
            else:
                self._failure_count = 0

    async def _on_failure(self) -> None:
        """Handle failed call."""
        async with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.time()

            if self._state == CircuitState.HALF_OPEN:
                self._state = CircuitState.OPEN
                logger.error(
                    "circuit_breaker_opened_from_half",
                    name=self.name,
                    failure_count=self._failure_count,
                )
            elif self._failure_count >= self.failure_threshold:
                self._state = CircuitState.OPEN
                logger.error(
                    "circuit_breaker_opened",
                    name=self.name,
                    failure_count=self._failure_count,
                    threshold=self.failure_threshold,
                )

    def get_metrics(self) -> dict[str, Any]:
        """Get circuit breaker metrics.
        
        Returns:
            Dictionary with current state and metrics.
        """
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            "last_failure_time": self._last_failure_time,
            "half_open_calls": self._half_open_calls,
        }


class CircuitBreakerRegistry:
    """Registry for managing multiple circuit breakers."""

    def __init__(self) -> None:
        """Initialize registry."""
        self._breakers: dict[str, CircuitBreaker] = {}

    def get(self, name: str) -> CircuitBreaker:
        """Get or create circuit breaker.
        
        Args:
            name: Circuit breaker name.
            
        Returns:
            Circuit breaker instance.
        """
        if name not in self._breakers:
            self._breakers[name] = CircuitBreaker(name=name)
        return self._breakers[name]

    def get_metrics(self) -> dict[str, dict[str, Any]]:
        """Get metrics for all circuit breakers.
        
        Returns:
            Dictionary of metrics by name.
        """
        return {name: cb.get_metrics() for name, cb in self._breakers.items()}


# Global registry instance
circuit_breaker_registry = CircuitBreakerRegistry()
