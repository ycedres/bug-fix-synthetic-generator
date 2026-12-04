"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jid import is_jid


def test_regression_last_digit_checked():
    result = is_jid("2024031510300012345x")
    assert result is False


def test_preservation_valid_and_non_string():
    assert is_jid("20240315103000123456") is True
    assert is_jid("20240315103000123456_minion-a") is True
    assert is_jid(20240315103000123456) is False
    assert is_jid("short") is False
