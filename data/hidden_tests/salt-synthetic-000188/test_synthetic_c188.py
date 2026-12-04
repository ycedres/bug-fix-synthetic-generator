"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.netplan_ip import _to_cidr


def test_regression_dotted_netmask_to_prefix():
    assert _to_cidr("10.0.0.5", "255.255.255.0") == "10.0.0.5/24"


def test_preservation_existing_cidr_and_invalid():
    assert _to_cidr("10.0.0.5/16", None) == "10.0.0.5/16"
    with pytest.raises(CommandExecutionError):
        _to_cidr("10.0.0.500", "24")
