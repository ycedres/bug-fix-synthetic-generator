"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.cache import CacheDict


def test_regression_expired_item_removed():
    d = CacheDict(-1)
    d["a"] = 1
    present = "a" in d
    assert present is False


def test_preservation_fresh_items():
    d = CacheDict(60)
    d["a"] = 1
    assert d["a"] == 1
    assert "a" in d
    assert "b" not in d
