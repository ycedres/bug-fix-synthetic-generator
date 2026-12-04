"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import sys

from salt.utils.find import _parse_size


def test_regression_plus_has_no_upper_bound():
    assert _parse_size("+1k") == (1024, sys.maxsize)


def test_preservation_minus_and_exact():
    assert _parse_size("-1k") == (0, 1024)
    assert _parse_size("2") == (2, 2)
