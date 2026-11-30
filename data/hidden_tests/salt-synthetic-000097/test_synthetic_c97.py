"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.platform import is_linux, is_windows


def test_regression_linux_detected():
    assert is_linux() is True


def test_preservation_windows_not_detected():
    assert is_windows() is False
