"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.network import cidr_to_ipv4_netmask


def test_regression_24_bit_netmask():
    assert cidr_to_ipv4_netmask(24) == "255.255.255.0"


def test_preservation_boundary_prefixes():
    assert cidr_to_ipv4_netmask(1) == "128.0.0.0"
    assert cidr_to_ipv4_netmask(32) == "255.255.255.255"
    assert cidr_to_ipv4_netmask(33) == ""
    assert cidr_to_ipv4_netmask("lol") == ""
