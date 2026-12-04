"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.textformat import TextFormat


def test_regression_reset_prefix_by_default():
    assert str(TextFormat("red")) == "\x1b[0;31m"


def test_preservation_explicit_reset_flag():
    assert str(TextFormat("red", reset=False)) == "\x1b[31m"
    assert str(TextFormat("red", "bold", reset=True)) == "\x1b[0;31;1m"
