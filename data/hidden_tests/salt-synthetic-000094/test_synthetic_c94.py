"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.stringutils import to_num


def test_regression_float_preserved():
    assert to_num("1.5") == 1.5


def test_preservation_int_and_text():
    assert to_num("12") == 12
    assert to_num("abc") == "abc"
