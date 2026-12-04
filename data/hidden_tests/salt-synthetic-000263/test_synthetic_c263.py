"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.smartos import _split_docker_uuid


def test_regression_repo_and_tag():
    assert _split_docker_uuid("plexinc/pms-docker:plexpass") == ("plexinc/pms-docker", "plexpass")


def test_preservation_not_docker():
    assert _split_docker_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8") == (None, None)
    assert _split_docker_uuid("") == (None, None)
    assert _split_docker_uuid(None) == (None, None)
