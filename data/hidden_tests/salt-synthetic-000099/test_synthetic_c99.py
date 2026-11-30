"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictdiffer import deep_diff


def test_regression_new_side_reported():
    assert deep_diff({"a": 1}, {"a": 2}).get("new") == {"a": 2}


def test_preservation_equal_and_old_only():
    assert deep_diff({"a": 1}, {"a": 1}) == {}
    assert deep_diff({"a": 1}, {}) == {"old": {"a": 1}}
