"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.saltclass import dict_merge


def test_regression_non_list_override():
    assert dict_merge({"a": [1]}, {"a": "x"})["a"] == "x"


def test_preservation_list_and_scalar():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": 1}) == {"a": 1}
