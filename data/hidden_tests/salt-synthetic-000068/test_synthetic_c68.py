"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictdiffer import deep_diff


def test_regression_old_only_is_reported():
    assert deep_diff({"a": 1}, {}).get("old") == {"a": 1}


def test_preservation_changed_and_equal():
    assert deep_diff({"a": 1}, {"a": 2}) == {"old": {"a": 1}, "new": {"a": 2}}
    assert deep_diff({"a": 1}, {"a": 1}) == {}
