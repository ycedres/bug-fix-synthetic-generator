"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.network import parse_host_port


def test_regression_ipv4_port():
    assert parse_host_port("10.11.12.13:4567")[1] == 4567


def test_preservation_host_only_and_ipv6():
    assert parse_host_port("10.11.12.13") == ("10.11.12.13", None)
    assert parse_host_port("[1234::5]:5678") == ("1234::5", 5678)
    assert parse_host_port("example.com") == ("example.com", None)
