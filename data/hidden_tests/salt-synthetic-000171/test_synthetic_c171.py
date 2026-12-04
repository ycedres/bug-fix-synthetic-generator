"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.dnsutil import _to_seconds


def test_regression_days():
    assert _to_seconds("2D") == 172800


def test_preservation_hours_plain_and_cap():
    assert _to_seconds("1h") == 3600
    assert _to_seconds("300") == 300
    assert _to_seconds("2W") == 604800
    assert _to_seconds("soon") == 604800
