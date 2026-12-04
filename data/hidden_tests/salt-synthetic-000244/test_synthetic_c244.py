"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.find import _parse_interval


def test_regression_units_are_summed():
    assert _parse_interval("1h30m") == (5400.0, 60, "")


def test_preservation_single_unit_and_modifier():
    assert _parse_interval("45s") == (45.0, 1, "")
    assert _parse_interval("+2d") == (172800.0, 86400, "+")
    with pytest.raises(ValueError):
        _parse_interval("soon")
