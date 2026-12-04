"""Thread-safe process-local active-allergen TTL cache."""

from threading import Lock
from time import monotonic


class AllergenCache:
    """Store public allergen metadata for a bounded process lifetime."""

    def __init__(self, ttl_minutes: int) -> None:
        """Initialize a cache with a positive TTL in minutes."""
        if ttl_minutes <= 0:
            raise ValueError("TTL minutes must be positive")
        self._ttl_seconds = ttl_minutes * 60
        self._lock = Lock()
        self._value = None
        self._expires_at = 0.0

    def get(self) -> list[dict] | None:
        """Return an unexpired cache value or None on miss."""
        with self._lock:
            if self._value is None or monotonic() >= self._expires_at:
                self._value = None
                return None
            return list(self._value)

    def set(self, value: list[dict]) -> None:
        """Store a cache value and reset its TTL."""
        with self._lock:
            self._value = list(value)
            self._expires_at = monotonic() + self._ttl_seconds

    def invalidate(self) -> None:
        """Clear the cached value and expiry."""
        with self._lock:
            self._value = None
            self._expires_at = 0.0
