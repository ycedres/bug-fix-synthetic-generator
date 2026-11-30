"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.stringutils import dequote, is_quoted


def test_regression_mismatched_quotes_are_not_quoted():
    assert is_quoted('"foo') == ""
    assert is_quoted("'bar\"") == ""
    assert dequote('"unterminated') == '"unterminated'


def test_preservation_matching_quotes():
    assert is_quoted('"foo"') == '"'
    assert is_quoted("'bar'") == "'"
    assert dequote("'bar'") == "bar"
    assert dequote('"a b"') == "a b"


def test_preservation_unquoted_values():
    assert is_quoted("plain") == ""
    assert is_quoted('foo"') == ""
    assert is_quoted(42) == ""
    assert dequote("plain") == "plain"
