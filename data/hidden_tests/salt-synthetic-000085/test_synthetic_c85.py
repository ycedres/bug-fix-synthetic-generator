"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.saltclass import dict_merge


def test_regression_dict_replaced_by_scalar():
    assert dict_merge({"a": {"b": 1}}, {"a": "x"}) == {"a": "x"}


def test_preservation_nested_and_lists():
    assert dict_merge({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
