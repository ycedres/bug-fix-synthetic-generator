"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.csf import _validate_direction_and_proto


def test_regression_both_direction():
    assert _validate_direction_and_proto("both", "tcp") is None


def test_preservation_in_out_invalid():
    assert _validate_direction_and_proto("in", "tcp") is None
    assert _validate_direction_and_proto("OUT", "udp") is None
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("up", "tcp")
