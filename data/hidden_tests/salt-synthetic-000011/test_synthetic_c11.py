"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.versions import version_cmp


def test_regression_equal_versions_compare_equal():
    assert version_cmp("1.0", "1.0") == 0
    assert version_cmp("3.10.0", "3.10.0") == 0


def test_preservation_strict_ordering():
    assert version_cmp("1.0", "2.0") == -1
    assert version_cmp("2.0", "1.0") == 1
    assert version_cmp("1.5.1", "1.5.2b2") == -1
