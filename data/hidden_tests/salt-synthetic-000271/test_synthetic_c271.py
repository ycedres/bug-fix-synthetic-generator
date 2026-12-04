"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.lvm import _convert_to_mb


def test_regression_sectors():
    assert _convert_to_mb("4096s") == 2.0


def test_preservation_other_units():
    assert _convert_to_mb("10g") == 10240
    assert _convert_to_mb(500) == 500
    assert _convert_to_mb("1t") == 1048576
