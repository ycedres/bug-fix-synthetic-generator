"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.json import dumps


def test_regression_unicode_literal_by_default():
    assert dumps({"x": "é"}).isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert dumps({"x": "é"}, ensure_ascii=True).isascii() is True
    assert dumps({"a": 1}) == '{"a": 1}'
