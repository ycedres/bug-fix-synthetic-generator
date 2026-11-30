"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.files import human_size_to_bytes


def test_regression_kilobytes():
    assert human_size_to_bytes("1K") == 1024


def test_preservation_units_and_plain():
    assert human_size_to_bytes("1M") == 1024 ** 2
    assert human_size_to_bytes("1G") == 1024 ** 3
    assert human_size_to_bytes("10") == 10
    assert human_size_to_bytes("2P") == 2 * 1024 ** 5
