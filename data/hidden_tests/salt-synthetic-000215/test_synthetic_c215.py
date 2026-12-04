"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.statuspage import _unique


def test_regression_duplicates_removed():
    assert _unique([{"a": 1}, {"a": 1}, {"b": 2}]) == [{"a": 1}, {"b": 2}]


def test_preservation_empty():
    assert _unique([]) == []
