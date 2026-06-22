"""Cache manager for deepwiki-py with MD5 hashing and TTL expiry."""

import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)


class CacheStats:
    """Tracks cache hit/miss statistics."""

    def __init__(self) -> None:
        self.hits: int = 0
        self.misses: int = 0

    @property
    def total_operations(self) -> int:
        return self.hits + self.misses

    @property
    def hit_rate(self) -> float:
        if self.total_operations == 0:
            return 0.0
        return self.hits / self.total_operations


class CacheManager:
    """Manages disk-based caching with MD5-hashed keys and TTL expiry."""

    def __init__(self, cache_dir: Path, enabled: bool = True, expire_hours: int = 24) -> None:
        self.cache_dir = cache_dir
        self.enabled = enabled
        self.expire_hours = expire_hours
        self._stats = CacheStats()

        if self.enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _hash(prompt: str) -> str:
        """Generate MD5 hash of prompt string."""
        return hashlib.md5(prompt.encode("utf-8")).hexdigest()

    def _cache_path(self, category: str, hash_val: str) -> Path:
        """Get filesystem path for a cache entry."""
        category_dir = self.cache_dir / category
        category_dir.mkdir(parents=True, exist_ok=True)
        return category_dir / f"{hash_val}.json"

    def get(self, category: str, prompt: str) -> Optional[Any]:
        """Retrieve cached data if present and not expired."""
        if not self.enabled:
            self._stats.misses += 1
            return None

        hash_val = self._hash(prompt)
        cache_file = self._cache_path(category, hash_val)

        if not cache_file.exists():
            self._stats.misses += 1
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                entry = json.load(f)

            timestamp = entry.get("timestamp", 0)
            age_hours = (time.time() - timestamp) / 3600.0

            if age_hours > self.expire_hours:
                logger.debug("Cache expired for %s/%s (age: %.1fh)", category, hash_val[:8], age_hours)
                cache_file.unlink(missing_ok=True)
                self._stats.misses += 1
                return None

            self._stats.hits += 1
            logger.debug("Cache hit for %s/%s", category, hash_val[:8])
            return entry.get("data")

        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Failed to read cache entry %s: %s", cache_file, e)
            self._stats.misses += 1
            return None

    def set(self, category: str, prompt: str, data: Any) -> None:
        """Store data in cache with current timestamp."""
        if not self.enabled:
            return

        hash_val = self._hash(prompt)
        cache_file = self._cache_path(category, hash_val)

        entry = {
            "timestamp": time.time(),
            "prompt_hash": hash_val,
            "data": data,
        }

        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(entry, f, ensure_ascii=False, indent=None)
            logger.debug("Cached result for %s/%s", category, hash_val[:8])
        except (TypeError, OSError) as e:
            logger.warning("Failed to write cache entry %s: %s", cache_file, e)

    def get_compression_cache(self, original: str, content_type: str) -> Optional[str]:
        """Get cached compression result for content."""
        category = f"compression_{content_type}"
        result = self.get(category, original)
        if result is not None and isinstance(result, str):
            return result
        return None

    def set_compression_cache(self, original: str, content_type: str, compressed: str) -> None:
        """Cache a compression result."""
        category = f"compression_{content_type}"
        self.set(category, original, compressed)

    @property
    def stats(self) -> dict:
        """Return cache statistics."""
        return {
            "hit_rate": self._stats.hit_rate,
            "total_operations": self._stats.total_operations,
            "hits": self._stats.hits,
            "misses": self._stats.misses,
        }
