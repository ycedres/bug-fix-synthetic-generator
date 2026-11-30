"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jinja import to_bool


def test_regression_string_one_is_true():
    assert to_bool("1") is True


def test_preservation_strings_ints_and_objects():
    assert to_bool("yes") is True
    assert to_bool("TRUE") is True
    assert to_bool("0") is False
    assert to_bool(1) is True
    assert to_bool(0) is False
    assert to_bool(None) is False
    assert to_bool([]) is False
    assert to_bool([0]) is True
