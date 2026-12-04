"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.firewalld import _parse_forward


def _fields(m):
    return (m.srcport, m.destport, m.protocol, m.destaddr)


def test_regression_three_part_mapping():
    assert _fields(_parse_forward("80:8080:tcp")) == ("80", "8080", "tcp", "")


def test_preservation_mapping_with_destination():
    assert _fields(_parse_forward("80:8080:tcp:10.0.0.5")) == ("80", "8080", "tcp", "10.0.0.5")
