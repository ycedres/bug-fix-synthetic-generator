"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.files import human_size_to_bytes


def test_regression_plain_bytes_accepted():
    assert human_size_to_bytes("10") == 10
    assert human_size_to_bytes(512) == 512


def test_preservation_units_and_invalid():
    assert human_size_to_bytes("1K") == 1024
    assert human_size_to_bytes("1M") == 1024 ** 2
    with pytest.raises(ValueError):
        human_size_to_bytes("1X")
