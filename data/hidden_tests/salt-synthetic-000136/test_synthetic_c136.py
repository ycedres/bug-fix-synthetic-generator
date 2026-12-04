"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.zfs import from_size


def test_regression_kilobytes():
    assert from_size("1K") == 1024


def test_preservation_none_and_plain_numbers():
    assert from_size("none") is None
    assert from_size(None) is None
    assert from_size(1000) == 1000
