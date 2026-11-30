"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jinja import unique


def test_regression_string_returns_set():
    assert isinstance(unique("aabb"), set) is True


def test_preservation_list_values():
    assert unique(["a", "b", "a"]) == ["a", "b"]
    assert unique(["a", "b"]) == ["a", "b"]
