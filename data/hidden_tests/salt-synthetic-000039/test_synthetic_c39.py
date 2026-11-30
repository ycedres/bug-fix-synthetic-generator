"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.network import is_ip


def test_regression_valid_addresses():
    assert is_ip("1.2.3.4") is True
    assert is_ip("::1") is True


def test_preservation_invalid_addresses():
    assert is_ip("not-an-ip") is False
    assert is_ip("999.1.1.1") is False
    assert is_ip("") is False
