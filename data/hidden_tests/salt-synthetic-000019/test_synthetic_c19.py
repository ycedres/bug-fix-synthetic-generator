"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictdiffer import recursive_diff


def test_regression_old_new_direction():
    d = recursive_diff({"a": 1}, {"a": 2})
    assert d.diffs["a"]["old"] == 1
    assert d.diffs["a"]["new"] == 2


def test_preservation_identical_dicts():
    assert recursive_diff({"a": 1}, {"a": 1}).diffs == {}
    assert recursive_diff({}, {}).diffs == {}
