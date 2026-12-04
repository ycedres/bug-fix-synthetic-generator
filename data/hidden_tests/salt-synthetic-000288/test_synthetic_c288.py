"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.smartos import _is_uuid


def test_regression_none():
    assert _is_uuid(None) is False


def test_preservation_strings():
    assert _is_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8") is True
    assert _is_uuid("plexinc/pms-docker:plexpass") is False
    assert _is_uuid("") is False
