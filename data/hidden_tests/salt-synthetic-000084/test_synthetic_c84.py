"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictdiffer import recursive_diff


def test_regression_missing_keys_ignored():
    assert recursive_diff({"a": 1}, {}).removed() == []


def test_preservation_changed_and_equal():
    assert recursive_diff({"a": 1}, {"a": 2}).diffs == {"a": {"old": 1, "new": 2}}
    assert recursive_diff({"a": 1}, {"a": 1}).diffs == {}
