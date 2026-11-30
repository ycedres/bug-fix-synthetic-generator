"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictdiffer import deep_diff


def test_regression_changed_key_has_old_and_new():
    diff = deep_diff({"a": 1}, {"a": 2})
    assert diff.get("old") == {"a": 1}
    assert diff.get("new") == {"a": 2}


def test_preservation_identical_dicts():
    assert deep_diff({"a": 1}, {"a": 1}) == {}
    assert deep_diff({}, {}) == {}


def test_preservation_ignored_equal_key():
    assert deep_diff({"a": 1}, {"a": 1}, ignore=["a"]) == {}
