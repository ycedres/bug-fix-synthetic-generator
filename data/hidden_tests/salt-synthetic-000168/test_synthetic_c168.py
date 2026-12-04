"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.textformat import TextFormat


def test_regression_text_followed_by_reset():
    assert TextFormat("red")("hi") == "\x1b[0;31mhi\x1b[0;0m"


def test_preservation_sequence():
    assert str(TextFormat("red")) == "\x1b[0;31m"
    assert repr(TextFormat("bold", reset=False)) == "\x1b[1m"
