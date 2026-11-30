"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.compat import cmp


def test_regression_ordering():
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
    assert cmp(1, 1) == 0


def test_preservation_dicts():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp({"a": 1}, {"a": 2}) == -1
