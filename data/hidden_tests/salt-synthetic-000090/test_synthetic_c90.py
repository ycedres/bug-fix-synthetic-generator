"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.compat import cmp


def test_regression_dict_order_value():
    assert cmp({"a": 1}, {"a": 2}) == -1


def test_preservation_dict_equal_and_scalars():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
