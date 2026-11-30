"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

import salt.utils.data


def test_regression_single_level_flatten():
    assert salt.utils.data.flatten([3, [4, [2]]], levels=1) == [3, 4, [2]]


def test_preservation_full_flatten_and_nulls():
    assert salt.utils.data.flatten([3, [4, [2]]]) == [3, 4, 2]
    assert salt.utils.data.flatten([3, None, "null", [4]]) == [3, 4]
    assert salt.utils.data.flatten([1, (2, 3)]) == [1, 2, 3]
    assert salt.utils.data.flatten(["ab", ["cd"]]) == ["ab", "cd"]


def test_preservation_zero_levels_and_cycles():
    assert salt.utils.data.flatten([3, [4, [2]]], levels=0) == [3, [4, [2]]]
    cyclic = [1]
    cyclic.append(cyclic)
    with pytest.raises(RecursionError):
        salt.utils.data.flatten(cyclic)
