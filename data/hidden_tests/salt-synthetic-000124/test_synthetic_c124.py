"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dns import _data_clean


def test_regression_quotes_removed_both_sides():
    assert _data_clean('"v=spf1 -all"') == "v=spf1 -all"


def test_preservation_unquoted_values():
    assert _data_clean("mail.example.com") == "mail.example.com"
    assert _data_clean("  10 mail.example.com\n") == "10 mail.example.com"
