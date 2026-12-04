"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jid import jid_to_time


def test_regression_month_name_matches_jid():
    assert jid_to_time("20240315103000123456") == "2024, Mar 15 10:30:00.123456"
    assert jid_to_time("20241201000000000001") == "2024, Dec 01 00:00:00.000001"


def test_preservation_invalid_length_returns_empty():
    assert jid_to_time("2024") == ""
    assert jid_to_time("20240315103000123456x") == ""
