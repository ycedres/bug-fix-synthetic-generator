"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.csf import _validate_direction_and_proto


def test_regression_udp6_accepted():
    assert _validate_direction_and_proto("in", "udp6") is None


def test_preservation_other_values():
    assert _validate_direction_and_proto("out", "tcp") is None
    assert _validate_direction_and_proto("both", "TCP6") is None
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("in", "icmp")
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("sideways", "tcp")
