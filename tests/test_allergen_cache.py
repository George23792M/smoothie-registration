"""Tests for the process-local allergen cache."""

from app.allergen_cache import AllergenCache


def test_cache_hit_returns_value_without_repopulation() -> None:
    """A fresh cache hit returns the cached public metadata."""
    cache = AllergenCache(ttl_minutes=5)
    cache.set([{"code": "milk", "display_name": "Milk"}])
    assert cache.get()[0]["code"] == "milk"


def test_cache_miss_and_expiry_return_none() -> None:
    """Misses and expired entries do not expose stale data."""
    cache = AllergenCache(ttl_minutes=1)
    assert cache.get() is None
    cache.set([{"code": "soy", "display_name": "Soy"}])
    cache._expires_at = 0.0
    assert cache.get() is None


def test_cache_invalidation_and_repopulation() -> None:
    """Invalidation clears a hit and allows a later fallback to repopulate."""
    cache = AllergenCache(ttl_minutes=5)
    cache.set([{"code": "peanut", "display_name": "Peanut"}])
    cache.invalidate()
    assert cache.get() is None
    cache.set([{"code": "peanut", "display_name": "Peanut"}])
    assert cache.get()[0]["code"] == "peanut"


def test_cache_rejects_non_positive_ttl() -> None:
    """A cache cannot be constructed with a zero or negative TTL."""
    for ttl in (0, -1):
        try:
            AllergenCache(ttl_minutes=ttl)
            raise AssertionError("non-positive TTL accepted")
        except ValueError:
            pass
