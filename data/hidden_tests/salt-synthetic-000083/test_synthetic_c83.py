"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.compat import cmp


def test_regression_equal_scalars():
    assert cmp(1, 1) == 0


def test_preservation_ordering_and_dicts():
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
    assert cmp({"a": 1}, {"a": 1}) == 0
