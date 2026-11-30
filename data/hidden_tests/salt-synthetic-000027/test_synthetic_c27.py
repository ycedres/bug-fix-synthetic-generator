"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.yamldumper import safe_dump


def test_regression_unicode_is_literal():
    out = safe_dump({"x": "é"})
    assert out.isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert safe_dump({"foo": "bar"}) == "{foo: bar}\n"
    out = safe_dump({"x": "é"}, allow_unicode=False)
    assert out.isascii() is True
