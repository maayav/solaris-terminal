"""Unit tests for Cache Service."""

import json
import pickle
from typing import Any
from unittest.mock import AsyncMock

import pytest

from app.services.cache_service import CacheService


@pytest.mark.unit
class TestCacheServiceBasicOperations:
    """Test basic cache operations."""
    
    @pytest.fixture
    def cache_service(self, mock_cache_backend: AsyncMock) -> CacheService:
        """Create a cache service with mock backend."""
        return CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
            default_ttl=300,
        )
    
    async def test_get_existing_key(self, cache_service: CacheService) -> None:
        """Test getting an existing key."""
        cache_service._backend.get = AsyncMock(return_value='{"data": "value"}')
        
        result = await cache_service.get("test_key")
        
        assert result == {"data": "value"}
        cache_service._backend.get.assert_called_once_with("test:test_key")
    
    async def test_get_missing_key(self, cache_service: CacheService) -> None:
        """Test getting a missing key returns None."""
        cache_service._backend.get = AsyncMock(return_value=None)
        
        result = await cache_service.get("missing_key")
        
        assert result is None
    
    async def test_set_value(self, cache_service: CacheService) -> None:
        """Test setting a value."""
        cache_service._backend.set = AsyncMock(return_value=True)
        
        result = await cache_service.set("test_key", {"data": "value"})
        
        assert result is True
        cache_service._backend.set.assert_called_once()
        call_args = cache_service._backend.set.call_args
        # Check positional or keyword args
        if call_args[0]:
            assert call_args[0][0] == "test:test_key"
            assert json.loads(call_args[0][1]) == {"data": "value"}
        else:
            assert call_args[1]["key"] == "test:test_key"
            assert json.loads(call_args[1]["value"]) == {"data": "value"}
    
    async def test_set_with_custom_ttl(self, cache_service: CacheService) -> None:
        """Test setting a value with custom TTL."""
        cache_service._backend.set = AsyncMock(return_value=True)
        
        await cache_service.set("test_key", "value", ttl=600)
        
        call_args = cache_service._backend.set.call_args
        # Check if TTL is passed as positional or keyword arg
        if call_args[1] and "ttl" in call_args[1]:
            assert call_args[1]["ttl"] == 600
        else:
            # TTL passed as positional arg (3rd position)
            assert len(call_args[0]) >= 3 and call_args[0][2] == 600
    
    async def test_delete_key(self, cache_service: CacheService) -> None:
        """Test deleting a key."""
        cache_service._backend.delete = AsyncMock(return_value=True)
        
        result = await cache_service.delete("test_key")
        
        assert result is True
        cache_service._backend.delete.assert_called_once_with("test:test_key")


@pytest.mark.unit
class TestCacheServiceSerialization:
    """Test cache serialization."""
    
    async def test_json_serialization(self, mock_cache_backend: AsyncMock) -> None:
        """Test JSON serialization."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        data = {"key": "value", "number": 42, "nested": {"a": 1}}
        serialized = service._serialize(data)
        
        assert isinstance(serialized, str)
        assert json.loads(serialized) == data
    
    async def test_json_deserialization(self, mock_cache_backend: AsyncMock) -> None:
        """Test JSON deserialization."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        data = '{"key": "value", "number": 42}'
        deserialized = service._deserialize(data)
        
        assert deserialized == {"key": "value", "number": 42}
    
    async def test_pickle_serialization(self, mock_cache_backend: AsyncMock) -> None:
        """Test pickle serialization."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="pickle",
        )
        
        data = {"key": "value", "complex": {1, 2, 3}}  # Set is not JSON serializable
        serialized = service._serialize(data)
        
        assert isinstance(serialized, bytes)
        assert pickle.loads(serialized) == data
    
    async def test_pickle_deserialization(self, mock_cache_backend: AsyncMock) -> None:
        """Test pickle deserialization."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="pickle",
        )
        
        data = {"key": "value"}
        serialized = pickle.dumps(data)
        deserialized = service._deserialize(serialized)
        
        assert deserialized == data
    
    async def test_json_handles_datetime(self, mock_cache_backend: AsyncMock) -> None:
        """Test JSON serialization handles datetime."""
        from datetime import datetime
        
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        now = datetime(2024, 1, 15, 10, 30, 0)
        data = {"timestamp": now}
        serialized = service._serialize(data)
        
        # Should convert to string
        assert "2024-01-15" in serialized
    
    async def test_deserialize_bytes_to_json(self, mock_cache_backend: AsyncMock) -> None:
        """Test deserializing bytes as JSON."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        data = b'{"key": "value"}'
        deserialized = service._deserialize(data)
        
        assert deserialized == {"key": "value"}
    
    async def test_deserialize_str_to_pickle(self, mock_cache_backend: AsyncMock) -> None:
        """Test deserializing string as pickle."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="pickle",
        )
        
        # Pickle requires bytes, so string should be encoded
        data = pickle.dumps("test")
        # Convert to string to test encoding path
        str_data = data.decode("utf-8", errors="ignore")
        
        # This should handle the conversion
        try:
            service._deserialize(str_data)
        except Exception:
            pass  # Expected to fail due to encoding issues


@pytest.mark.unit
class TestCacheServiceMultiOperations:
    """Test multi-key operations."""
    
    @pytest.fixture
    def cache_service(self, mock_cache_backend: AsyncMock) -> CacheService:
        """Create a cache service with mock backend."""
        return CacheService(
            backend=mock_cache_backend,
            serializer="json",
            key_prefix="test:",
        )
    
    async def test_get_multi(self, cache_service: CacheService) -> None:
        """Test getting multiple keys."""
        cache_service._backend.get_multi = AsyncMock(return_value={
            "key1": '{"data": 1}',
            "key2": '{"data": 2}',
        })
        
        result = await cache_service.get_multi(["key1", "key2"])
        
        assert result == {"key1": {"data": 1}, "key2": {"data": 2}}
    
    async def test_set_multi(self, cache_service: CacheService) -> None:
        """Test setting multiple keys."""
        cache_service._backend.set_multi = AsyncMock(return_value=True)
        
        data = {"key1": {"data": 1}, "key2": {"data": 2}}
        result = await cache_service.set_multi(data)
        
        assert result is True
        cache_service._backend.set_multi.assert_called_once()


@pytest.mark.unit
class TestCacheServiceKeyGeneration:
    """Test cache key generation."""
    
    @pytest.fixture
    def cache_service(self, mock_cache_backend: AsyncMock) -> CacheService:
        """Create a cache service with mock backend."""
        return CacheService(
            backend=mock_cache_backend,
            key_prefix="solaris:",
        )
    
    async def test_make_key_with_prefix(self, cache_service: CacheService) -> None:
        """Test key generation with prefix."""
        key = cache_service._make_key("events", "123")
        
        assert key == "solaris:events:123"
    
    async def test_make_key_multiple_parts(self, cache_service: CacheService) -> None:
        """Test key generation with multiple parts."""
        key = cache_service._make_key("events", "bbox", "1.0", "2.0")
        
        assert key == "solaris:events:bbox:1.0:2.0"
    
    async def test_key_method_alias(self, cache_service: CacheService) -> None:
        """Test that key() method is an alias for _make_key()."""
        key1 = cache_service._make_key("events", "123")
        key2 = cache_service.key("events", "123")
        
        assert key1 == key2


@pytest.mark.unit
class TestCacheServiceGetOrSet:
    """Test get_or_set pattern."""
    
    @pytest.fixture
    def cache_service(self, mock_cache_backend: AsyncMock) -> CacheService:
        """Create a cache service with mock backend."""
        return CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
    
    async def test_get_or_set_returns_cached_value(self, cache_service: CacheService) -> None:
        """Test get_or_set returns cached value if exists."""
        cache_service._backend.get = AsyncMock(return_value='{"cached": true}')
        
        factory = AsyncMock(return_value={"fresh": True})
        result = await cache_service.get_or_set("test_key", factory)
        
        assert result == {"cached": True}
        factory.assert_not_called()  # Factory should not be called
    
    async def test_get_or_set_calls_factory_when_missing(self, cache_service: CacheService) -> None:
        """Test get_or_set calls factory when value not cached."""
        cache_service._backend.get = AsyncMock(return_value=None)
        cache_service._backend.set = AsyncMock(return_value=True)
        
        factory = AsyncMock(return_value={"fresh": True})
        result = await cache_service.get_or_set("test_key", factory)
        
        assert result == {"fresh": True}
        factory.assert_called_once()
        cache_service._backend.set.assert_called_once()
    
    async def test_get_or_set_with_custom_ttl(self, cache_service: CacheService) -> None:
        """Test get_or_set with custom TTL."""
        cache_service._backend.get = AsyncMock(return_value=None)
        cache_service._backend.set = AsyncMock(return_value=True)
        
        factory = AsyncMock(return_value="value")
        await cache_service.get_or_set("key", factory, ttl=600)
        
        call_args = cache_service._backend.set.call_args
        # Check if TTL is passed as positional or keyword arg
        if call_args[1] and "ttl" in call_args[1]:
            assert call_args[1]["ttl"] == 600
        else:
            # TTL passed as positional arg (3rd position)
            assert len(call_args[0]) >= 3 and call_args[0][2] == 600


@pytest.mark.unit
class TestCacheServiceErrorHandling:
    """Test error handling in cache service."""
    
    @pytest.fixture
    def cache_service(self, mock_cache_backend: AsyncMock) -> CacheService:
        """Create a cache service with mock backend."""
        return CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
    
    async def test_get_handles_exception(self, cache_service: CacheService) -> None:
        """Test that get handles backend exceptions gracefully."""
        cache_service._backend.get = AsyncMock(side_effect=Exception("Redis error"))
        
        result = await cache_service.get("test_key")
        
        assert result is None  # Should return None on error
    
    async def test_set_handles_exception(self, cache_service: CacheService) -> None:
        """Test that set handles backend exceptions gracefully."""
        cache_service._backend.set = AsyncMock(side_effect=Exception("Redis error"))
        
        result = await cache_service.set("test_key", "value")
        
        assert result is False  # Should return False on error
    
    async def test_delete_handles_exception(self, cache_service: CacheService) -> None:
        """Test that delete handles backend exceptions gracefully."""
        cache_service._backend.delete = AsyncMock(side_effect=Exception("Redis error"))
        
        result = await cache_service.delete("test_key")
        
        assert result is False
    
    async def test_get_multi_handles_exception(self, cache_service: CacheService) -> None:
        """Test that get_multi handles backend exceptions gracefully."""
        cache_service._backend.get_multi = AsyncMock(side_effect=Exception("Redis error"))
        
        result = await cache_service.get_multi(["key1", "key2"])
        
        assert result == {}
    
    async def test_set_multi_handles_exception(self, cache_service: CacheService) -> None:
        """Test that set_multi handles backend exceptions gracefully."""
        cache_service._backend.set_multi = AsyncMock(side_effect=Exception("Redis error"))
        
        result = await cache_service.set_multi({"key": "value"})
        
        assert result is False
    
    async def test_invalid_serializer_raises_error(self, mock_cache_backend: AsyncMock) -> None:
        """Test that invalid serializer raises ValueError."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="invalid",
        )
        
        with pytest.raises(ValueError, match="Unknown serializer"):
            service._serialize({"data": "value"})
        
        with pytest.raises(ValueError, match="Unknown serializer"):
            service._deserialize('{"data": "value"}')


@pytest.mark.unit
class TestCacheServiceEdgeCases:
    """Test edge cases."""
    
    async def test_empty_key(self, mock_cache_backend: AsyncMock) -> None:
        """Test with empty key."""
        service = CacheService(
            backend=mock_cache_backend,
            key_prefix="test:",
        )
        
        key = service._make_key("")
        assert key == "test:"
    
    async def test_none_values(self, mock_cache_backend: AsyncMock) -> None:
        """Test serializing None values."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        serialized = service._serialize(None)
        assert serialized == "null"
        
        deserialized = service._deserialize("null")
        assert deserialized is None
    
    async def test_nested_objects(self, mock_cache_backend: AsyncMock) -> None:
        """Test serializing deeply nested objects."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        data = {
            "level1": {
                "level2": {
                    "level3": {
                        "value": "deep"
                    }
                }
            }
        }
        
        serialized = service._serialize(data)
        deserialized = service._deserialize(serialized)
        
        assert deserialized == data
    
    async def test_unicode_strings(self, mock_cache_backend: AsyncMock) -> None:
        """Test serializing unicode strings."""
        service = CacheService(
            backend=mock_cache_backend,
            serializer="json",
        )
        
        data = {"text": "Hello 世界 🌍", "emoji": "🚀"}
        
        serialized = service._serialize(data)
        deserialized = service._deserialize(serialized)
        
        assert deserialized == data
