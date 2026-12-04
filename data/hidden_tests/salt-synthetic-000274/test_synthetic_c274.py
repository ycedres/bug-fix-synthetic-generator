"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.highstate_return import _dict_to_name_value


def test_regression_nested_dict_converted():
    assert _dict_to_name_value({"pkg": {"z": 1, "a": 2}}) == [{"pkg": [{"a": 2}, {"z": 1}]}]


def test_preservation_flat_and_scalar():
    assert _dict_to_name_value({"b": 1, "a": 2}) == [{"a": 2}, {"b": 1}]
    assert _dict_to_name_value("text") == "text"
