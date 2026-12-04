"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import sys

import pytest

from salt.utils.find import _parse_size


def test_regression_exact_size_range_is_one_unit():
    assert _parse_size("1k") == (1024, 2047)
    assert _parse_size("10") == (10, 10)


def test_preservation_open_ranges():
    assert _parse_size("+1k") == (1024, sys.maxsize)
    assert _parse_size("-2m") == (0, 2 * 2**20)


def test_preservation_invalid_size():
    with pytest.raises(ValueError):
        _parse_size("abc")
