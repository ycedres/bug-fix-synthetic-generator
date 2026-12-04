"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.selinux import _parse_protocol_port


def test_regression_port_range_kept():
    assert _parse_protocol_port("udp/20-21", None, None) == ("udp", "20-21")


def test_preservation_invalid_names():
    with pytest.raises(SaltInvocationError):
        _parse_protocol_port("ssh", None, None)
    with pytest.raises(SaltInvocationError):
        _parse_protocol_port("icmp/80", "icmp", "80")
