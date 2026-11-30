"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.yamldumper import dump


def test_regression_unicode_literal():
    assert dump({"x": "é"}).isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert dump({"x": "é"}, allow_unicode=False).isascii() is True
    assert dump({"a": 1}) == "{a: 1}\n"
