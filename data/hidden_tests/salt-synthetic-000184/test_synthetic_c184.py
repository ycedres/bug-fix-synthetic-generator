"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.smartos_imgadm import _split_docker_uuid


def test_regression_tag_after_colon():
    assert _split_docker_uuid("busybox:latest") == ("busybox", "latest")


def test_preservation_invalid_input():
    assert _split_docker_uuid(None) == (None, None)
    assert _split_docker_uuid("busybox") == (None, None)
    assert _split_docker_uuid("a:b:c") == (None, None)
