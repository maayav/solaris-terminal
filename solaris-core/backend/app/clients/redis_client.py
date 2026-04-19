"""Redis client for caching."""

import json
from typing import Any

import redis.asyncio as redis
import structlog

from app.config import settings

logger = structlog.get_logger()


class RedisClient:
    """Async Redis client wrapper for caching operations."""

    def __init__(self) -> None:
        """Initialize Redis client."""
        self._client: redis.Redis | None = None
        self._config = settings.redis

    async def connect(self) -> None:
        """Establish connection to Redis."""
        try:
            # Build connection kwargs - only include ssl if True
            # redis.from_url doesn't accept ssl=False explicitly
            kwargs = {
                "password": self._config.password.get_secret_value()
                if self._config.password
                else None,
                "socket_timeout": self._config.socket_timeout,
                "socket_connect_timeout": self._config.socket_connect_timeout,
                "retry_on_timeout": self._config.retry_on_timeout,
                "decode_responses": True,
            }
            
            # Only add ssl parameter if it's True
            if self._config.ssl:
                kwargs["ssl"] = True
            
            self._client = redis.from_url(
                str(self._config.url),
                **kwargs,
            )
            # Test connection
            await self._client.ping()
            logger.info("redis_connected")
        except Exception as e:
            logger.error("redis_connection_failed", error=str(e))
            raise

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._client:
            await self._client.close()
            logger.info("redis_disconnected")

    def _make_key(self, key: str) -> str:
        """Add prefix to key.
        
        Args:
            key: Original key.
            
        Returns:
            str: Key with prefix.
        """
        return f"{settings.cache.key_prefix}{key}"

    async def get(self, key: str) -> Any | None:
        """Get value from cache.
        
        Args:
            key: Cache key.
            
        Returns:
            Cached value or None if not found.
        """
        if not self._client:
            return None
        
        try:
            prefixed_key = self._make_key(key)
            value = await self._client.get(prefixed_key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.warning("redis_get_error", key=key, error=str(e))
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
            bool: True if successful.
        """
        if not self._client:
            return False
        
        try:
            prefixed_key = self._make_key(key)
            serialized = json.dumps(value, default=str)
            
            if ttl:
                await self._client.setex(prefixed_key, ttl, serialized)
            else:
                await self._client.set(prefixed_key, serialized)
            
            return True
        except Exception as e:
            logger.warning("redis_set_error", key=key, error=str(e))
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache.
        
        Args:
            key: Cache key.
            
        Returns:
            bool: True if deleted.
        """
        if not self._client:
            return False
        
        try:
            prefixed_key = self._make_key(key)
            result = await self._client.delete(prefixed_key)
            return result > 0
        except Exception as e:
            logger.warning("redis_delete_error", key=key, error=str(e))
            return False

    async def get_multi(self, keys: list[str]) -> dict[str, Any]:
        """Get multiple values from cache.
        
        Args:
            keys: List of cache keys.
            
        Returns:
            dict: Dictionary of key-value pairs for found keys.
        """
        if not self._client or not keys:
            return {}
        
        try:
            prefixed_keys = [self._make_key(k) for k in keys]
            values = await self._client.mget(prefixed_keys)
            
            result = {}
            for key, value in zip(keys, values):
                if value:
                    result[key] = json.loads(value)
            
            return result
        except Exception as e:
            logger.warning("redis_get_multi_error", error=str(e))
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
            bool: True if successful.
        """
        if not self._client or not mapping:
            return False
        
        try:
            pipe = self._client.pipeline()
            
            for key, value in mapping.items():
                prefixed_key = self._make_key(key)
                serialized = json.dumps(value, default=str)
                
                if ttl:
                    pipe.setex(prefixed_key, ttl, serialized)
                else:
                    pipe.set(prefixed_key, serialized)
            
            await pipe.execute()
            return True
        except Exception as e:
            logger.warning("redis_set_multi_error", error=str(e))
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache.
        
        Args:
            key: Cache key.
            
        Returns:
            bool: True if key exists.
        """
        if not self._client:
            return False
        
        try:
            prefixed_key = self._make_key(key)
            result = await self._client.exists(prefixed_key)
            return result > 0
        except Exception as e:
            logger.warning("redis_exists_error", key=key, error=str(e))
            return False

    async def flush_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern.
        
        Args:
            pattern: Key pattern (e.g., "events:*").
            
        Returns:
            int: Number of keys deleted.
        """
        if not self._client:
            return 0
        
        try:
            prefixed_pattern = self._make_key(pattern)
            keys = []
            async for key in self._client.scan_iter(match=prefixed_pattern):
                keys.append(key)
            
            if keys:
                await self._client.delete(*keys)
            
            return len(keys)
        except Exception as e:
            logger.warning("redis_flush_pattern_error", pattern=pattern, error=str(e))
            return 0


# Global client instance
redis_client = RedisClient()
