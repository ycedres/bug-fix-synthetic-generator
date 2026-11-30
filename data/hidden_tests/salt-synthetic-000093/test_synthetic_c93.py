"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.data import flatten


def test_regression_null_strings_removed():
    assert len(flatten([1, "None", "null", 2])) == 2


def test_preservation_none_and_nested():
    assert flatten([1, None, 2]) == [1, 2]
    assert flatten([3, [4, [2]]], levels=1) == [3, 4, [2]]
