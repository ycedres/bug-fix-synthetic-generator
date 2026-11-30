"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.saltclass import dict_merge


def test_regression_nested_merge_path():
    assert dict_merge({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }


def test_preservation_lists_and_scalars():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": 1}) == {"a": 1}
