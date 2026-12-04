"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.git import _revs_equal


def test_regression_short_sha_matches():
    assert _revs_equal("a1b2c3d4e5f60718293a4b5c6d7e8f9012345678", "a1b2c3d", "sha1")


def test_preservation_none_and_branch_names():
    assert _revs_equal(None, None, "sha1")
    assert not _revs_equal(None, "a1b2c3d", "sha1")
    assert _revs_equal("main", "main", "branch")
    assert not _revs_equal("main", "dev", "branch")
