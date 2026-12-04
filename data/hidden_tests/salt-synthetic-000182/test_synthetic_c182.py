"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.ipset import _parse_member


def test_regression_non_strict_network():
    assert [str(p) for p in _parse_member("hash:net", "10.0.0.1/24")] == ["10.0.0.0/24"]


def test_preservation_ports_comments_and_strict():
    parsed = _parse_member("hash:ip,port", "10.0.0.1,80 comment")
    assert [str(p) for p in parsed] == ["10.0.0.1", "80", "comment"]
    assert parsed[1] == 80
    assert [str(p) for p in _parse_member("hash:net", "10.0.0.1/24", strict=True)] == ["10.0.0.1/24"]
