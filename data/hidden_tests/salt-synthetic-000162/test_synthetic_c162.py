"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.immutabletypes import freeze


def test_regression_list_plus_frozen_list():
    assert [0] + freeze([1, 2]) == [0, 1, 2]


def test_preservation_frozen_list_plus_list():
    assert freeze([1]) + [2] == [1, 2]
    assert list(freeze([1, 2])) == [1, 2]
