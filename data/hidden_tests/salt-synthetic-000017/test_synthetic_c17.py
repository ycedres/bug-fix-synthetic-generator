"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.args import parse_kwarg


def test_regression_plain_word_is_not_a_kwarg():
    assert parse_kwarg("foobar") == (None, None)


def test_regression_malformed_kwarg_is_not_a_kwarg():
    assert parse_kwarg("foo==bar") == (None, None)


def test_preservation_kwarg_forms():
    assert parse_kwarg("foo=bar") == ("foo", "bar")
    assert parse_kwarg("foo=") == ("foo", "")
