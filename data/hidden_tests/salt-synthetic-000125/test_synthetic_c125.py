"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.dns import srv_name


def test_regression_numeric_service_port_validated():
    with pytest.raises(ValueError):
        srv_name("70000", "tcp", "example.com")


def test_preservation_names():
    assert srv_name("ldap", "tcp", "example.com") == "_ldap._tcp.example.com"
    assert srv_name("389", "udp", "example.com") == "_389._udp.example.com"
