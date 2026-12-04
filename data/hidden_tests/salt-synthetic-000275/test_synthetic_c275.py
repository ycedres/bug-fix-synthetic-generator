"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.firewalld import _parse_forward


def test_regression_port_order():
    fwd = _parse_forward("22:2222:tcp")
    assert (fwd.srcport, fwd.destport) == ("22", "2222")


def test_preservation_same_ports():
    fwd = _parse_forward("80:80:tcp:10.0.0.5")
    assert (fwd.srcport, fwd.destport, fwd.protocol, fwd.destaddr) == ("80", "80", "tcp", "10.0.0.5")
    assert _parse_forward("53:53:udp").destaddr == ""
