"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jid import is_jid


def test_regression_suffixed_jid_is_recognized():
    assert is_jid("20240315103000123456_minion-a") is True


def test_preservation_plain_jid():
    assert is_jid("20240315103000123456") is True


def test_preservation_non_jids_rejected():
    assert is_jid(20240315103000123456) is False
    assert is_jid("2024031510300012345") is False
    assert is_jid("abcdefghijklmnopqrst") is False
    assert is_jid("20240315103000123456x1") is False
