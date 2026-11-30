"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.stringutils import to_num


def test_regression_floats_and_text():
    assert to_num("1.5") == 1.5
    assert to_num("1e3") == 1000.0
    assert to_num("abc") == "abc"


def test_preservation_integers():
    assert to_num("12") == 12
    assert isinstance(to_num("12"), int)
    assert to_num("-7") == -7
    assert to_num(5) == 5
