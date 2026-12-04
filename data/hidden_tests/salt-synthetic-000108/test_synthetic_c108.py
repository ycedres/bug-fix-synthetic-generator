"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.find import _parse_interval


def test_regression_resolution_is_smallest_unit():
    assert _parse_interval("1w3d") == (864000.0, 86400, "")
    assert _parse_interval("2h30m") == (9000.0, 60, "")


def test_preservation_single_unit_and_modifier():
    assert _parse_interval("2h") == (7200.0, 3600, "")
    assert _parse_interval("+30m") == (1800.0, 60, "+")


def test_preservation_invalid_interval():
    with pytest.raises(ValueError):
        _parse_interval("soon")
