"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.namecheap import string_to_value


def test_regression_integer_strings_stay_int():
    assert type(string_to_value("42")) is int


def test_preservation_bools_floats_strings():
    assert string_to_value("TRUE") is True
    assert string_to_value("false") is False
    assert string_to_value("1.5") == 1.5
    assert string_to_value("abc") == "abc"
    assert string_to_value("42") == 42
