"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.dns import _to_port


def test_regression_port_zero_rejected():
    with pytest.raises(ValueError):
        _to_port(0)


def test_preservation_valid_and_invalid_ports():
    assert _to_port("443") == 443
    assert _to_port(1) == 1
    assert _to_port(65535) == 65535
    for bad in (65536, -1, "abc"):
        with pytest.raises(ValueError):
            _to_port(bad)
