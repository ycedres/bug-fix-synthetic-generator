"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import salt.utils.data


def test_regression_non_dict_items_rejected():
    assert salt.utils.data.is_dictlist([1, {"a": 1}]) is False
    assert salt.utils.data.is_dictlist(["a", "b"]) is False
    assert salt.utils.data.is_dictlist([{"a": 1}, "b"]) is False


def test_preservation_valid_dictlists():
    assert salt.utils.data.is_dictlist([{"a": 1}, {"b": 2}]) is True
    assert salt.utils.data.is_dictlist([]) is True


def test_preservation_invalid_shapes():
    assert salt.utils.data.is_dictlist([{"a": 1, "b": 2}]) is False
    assert salt.utils.data.is_dictlist({"a": 1}) is False
    assert salt.utils.data.is_dictlist("abc") is False
