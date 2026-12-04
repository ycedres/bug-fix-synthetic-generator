"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.highstate_return import _dict_to_name_value


def test_regression_sorted_by_name():
    assert _dict_to_name_value({"b": 1, "a": 2}) == [{"a": 2}, {"b": 1}]


def test_preservation_nested_and_non_dict():
    assert _dict_to_name_value({"x": {"y": 1}}) == [{"x": [{"y": 1}]}]
    assert _dict_to_name_value("text") == "text"
