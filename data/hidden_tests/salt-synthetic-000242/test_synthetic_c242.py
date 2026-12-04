"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jid import jid_to_time


def test_regression_suffix_not_in_time():
    assert jid_to_time("20240315103000123456_web1") == "2024, Mar 15 10:30:00.123456"


def test_preservation_plain_and_invalid():
    assert jid_to_time("20240315103000123456") == "2024, Mar 15 10:30:00.123456"
    assert jid_to_time("123") == ""
