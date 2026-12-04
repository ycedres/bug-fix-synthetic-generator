"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.immutabletypes import freeze


def test_regression_lists_freeze_to_immutable_list():
    assert type(freeze([1, 2])).__name__ == "ImmutableList"


def test_preservation_dicts_sets_scalars():
    assert type(freeze({"a": 1})).__name__ == "ImmutableDict"
    assert type(freeze({1})).__name__ == "ImmutableSet"
    assert freeze(5) == 5
