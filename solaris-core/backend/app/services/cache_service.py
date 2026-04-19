"""Cache service abstraction layer for multi-level caching."""

import json
import pickle
from typing import Any, Protocol

import structlog

from app.clients.redis_client import RedisClient
from app.config import settings

logger = structlog.get_logger()


class CacheBackend(Protocol):
    """Protocol for cache backend implementations."""

    async def get(self, key: str) -> Any | None:
        """Get value from cache."""
        ...

    async def set(
        self, key: str, value: Any, ttl: int | None = None
    ) -> bool:
        """Set value in cache."""
        ...

    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        ...

    async def get_multi(self, keys: list[str]) -> dict[str, Any]:
        """Get multiple values from cache."""
        ...

    async def set_multi(
        self, mapping: dict[str, Any], ttl: int | None = None
    ) -> bool:
        """Set multiple values in cache."""
        ...


class CacheService:
    """Multi-level caching service.
    
    Provides abstraction over cache backends with serialization,
    key generation, and TTL management.
    
    Example:
        cache = CacheService(redis_client)
        
        # Cache with default TTL
        await cache.set("events:123", event_data)
        
        # Cache with custom TTL
        await cache.set("quotes:AAPL", quote_data, ttl=60)
        
        # Get from cache
        data = await cache.get("events:123")
    """

    def __init__(
        self,
        backend: CacheBackend,
        serializer: str = "json",
        key_prefix: str | None = None,
        default_ttl: int | None = None,
    ) -> None:
        """Initialize cache service.
        
        Args:
            backend: Cache backend implementation.
            serializer: Serialization format ('json' or 'pickle').
            key_prefix: Prefix for all cache keys.
            default_ttl: Default TTL in seconds.
        """
        self._backend = backend
        self._serializer = serializer
        self._key_prefix = key_prefix or settings.cache.key_prefix
        self._default_ttl = default_ttl or settings.cache.default_ttl_seconds

    def _make_key(self, *parts: str) -> str:
        """Generate cache key from parts.
        
        Args:
            *parts: Key parts to join.
            
        Returns:
            Formatted cache key.
        """
        return f"{self._key_prefix}{':'.join(parts)}"

    def _serialize(self, value: Any) -> str | bytes:
        """Serialize value for storage.
        
        Args:
            value: Value to serialize.
            
        Returns:
            Serialized value.
        """
        if self._serializer == "json":
            return json.dumps(value, default=str)
        elif self._serializer == "pickle":
            return pickle.dumps(value)
        else:
            raise ValueError(f"Unknown serializer: {self._serializer}")

    def _deserialize(self, data: str | bytes) -> Any:
        """Deserialize value from storage.
        
        Args:
            data: Serialized data.
            
        Returns:
            Deserialized value.
        """
        if self._serializer == "json":
            if isinstance(data, bytes):
                data = data.decode("utf-8")
            return json.loads(data)
        elif self._serializer == "pickle":
            if isinstance(data, str):
                data = data.encode("utf-8")
            return pickle.loads(data)
        else:
            raise ValueError(f"Unknown serializer: {self._serializer}")

    async def get(self, key: str) -> Any | None:
        """Get value from cache.
        
        Args:
            key: Cache key.
            
        Returns:
            Cached value or None.
        """
        try:
            full_key = self._make_key(key)
            data = await self._backend.get(full_key)
            if data is None:
                return None
            return self._deserialize(data)
        except Exception as e:
            logger.warning("cache_get_error", key=key, error=str(e))
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
    ) -> bool:
        """Set value in cache.
        
        Args:
            key: Cache key.
            value: Value to cache.
            ttl: Time to live in seconds.
            
        Returns:
            True if successful.
        """
        try:
            full_key = self._make_key(key)
            serialized = self._serialize(value)
            return await self._backend.set(full_key, serialized, ttl=ttl or self._default_ttl)
        except Exception as e:
            logger.warning("cache_set_error", key=key, error=str(e))
            return False

    async def delete(self, key: str) -> bool:
        """Delete value from cache.
        
        Args:
            key: Cache key.
            
        Returns:
            True if deleted.
        """
        try:
            full_key = self._make_key(key)
            return await self._backend.delete(full_key)
        except Exception as e:
            logger.warning("cache_delete_error", key=key, error=str(e))
            return False

    async def get_multi(self, keys: list[str]) -> dict[str, Any]:
        """Get multiple values from cache.
        
        Args:
            keys: List of cache keys.
            
        Returns:
            Dictionary of found key-value pairs.
        """
        try:
            results = await self._backend.get_multi(keys)
            return {k: self._deserialize(v) for k, v in results.items()}
        except Exception as e:
            logger.warning("cache_get_multi_error", error=str(e))
            return {}

    async def set_multi(
        self,
        mapping: dict[str, Any],
        ttl: int | None = None,
    ) -> bool:
        """Set multiple values in cache.
        
        Args:
            mapping: Dictionary of key-value pairs.
            ttl: Time to live in seconds.
            
        Returns:
            True if successful.
        """
        try:
            serialized = {k: self._serialize(v) for k, v in mapping.items()}
            return await self._backend.set_multi(serialized, ttl or self._default_ttl)
        except Exception as e:
            logger.warning("cache_set_multi_error", error=str(e))
            return False

    async def get_or_set(
        self,
        key: str,
        factory: callable,
        ttl: int | None = None,
    ) -> Any:
        """Get value from cache or compute and store.
        
        Args:
            key: Cache key.
            factory: Async function to compute value if not cached.
            ttl: Time to live in seconds.
            
        Returns:
            Cached or computed value.
        """
        value = await self.get(key)
        if value is not None:
            return value

        value = await factory()
        await self.set(key, value, ttl)
        return value

    def key(self, *parts: str) -> str:
        """Generate cache key.
        
        Args:
            *parts: Key parts.
            
        Returns:
            Formatted cache key.
        """
        return self._make_key(*parts)


# Factory function for creating cache service with Redis
def create_cache_service(redis_client: RedisClient) -> CacheService:
    """Create cache service with Redis backend.
    
    Args:
        redis_client: Redis client instance.
        
    Returns:
        Configured cache service.
    """
    return CacheService(
        backend=redis_client,
        serializer="json",
        key_prefix=settings.cache.key_prefix,
        default_ttl=settings.cache.default_ttl_seconds,
    )
