"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

import salt.exceptions
from salt.states.lvm import _convert_to_mb


def test_regression_gigabytes():
    assert _convert_to_mb("2G") == 2048


def test_preservation_other_units():
    assert _convert_to_mb("100") == 100
    assert _convert_to_mb("512mb") == 512
    assert _convert_to_mb("1T") == 1048576
    assert _convert_to_mb("4096s") == 2
    with pytest.raises(salt.exceptions.ArgumentValueError):
        _convert_to_mb("10x")
