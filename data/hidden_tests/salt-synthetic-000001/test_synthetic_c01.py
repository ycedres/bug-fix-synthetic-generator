"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import salt.utils.data


def test_regression_zero_values_are_not_true():
    for value in (0, "0", 0.0, "0.0"):
        assert salt.utils.data.is_true(value) is False, value


def test_preservation_positive_numbers_are_true():
    for value in (1, "1", 2.5, "10"):
        assert salt.utils.data.is_true(value) is True, value


def test_preservation_negative_numbers_are_not_true():
    for value in (-1, "-1", "-2.5"):
        assert salt.utils.data.is_true(value) is False, value


def test_preservation_strings_and_objects():
    assert salt.utils.data.is_true("true") is True
    assert salt.utils.data.is_true("True") is True
    assert salt.utils.data.is_true("yes") is False
    assert salt.utils.data.is_true("") is False
    assert salt.utils.data.is_true(None) is False
    assert salt.utils.data.is_true([]) is False
    assert salt.utils.data.is_true({"a": 1}) is True
