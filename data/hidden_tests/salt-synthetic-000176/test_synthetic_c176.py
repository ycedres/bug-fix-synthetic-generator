"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.system import _strip_quotes


def test_regression_unbalanced_quote_kept():
    assert _strip_quotes("'OK") == "'OK"


def test_preservation_quoted_and_plain():
    assert _strip_quotes("'Europe/Madrid'") == "Europe/Madrid"
    assert _strip_quotes('"x"') == "x"
    assert _strip_quotes("plain") == "plain"
