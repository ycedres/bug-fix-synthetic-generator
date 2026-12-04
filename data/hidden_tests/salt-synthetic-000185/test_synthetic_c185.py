"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.smartos_imgadm import _is_uuid


def test_regression_standard_uuid():
    assert _is_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8")


def test_preservation_non_uuids():
    assert not _is_uuid("busybox:latest")
    assert not _is_uuid(None)
    assert not _is_uuid("")
