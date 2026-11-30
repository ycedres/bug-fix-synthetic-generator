"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.versions import version_cmp


def test_regression_ignore_epoch_strips_epoch():
    assert version_cmp("1:2.0", "2.0", ignore_epoch=True) == 0
    assert version_cmp("2:3.1", "3.1", ignore_epoch=True) == 0


def test_preservation_without_ignore_epoch():
    assert version_cmp("1:2.0", "1:2.0", ignore_epoch=False) == 0


def test_preservation_strict_ordering():
    assert version_cmp("1.0", "2.0") == -1
    assert version_cmp("2.0", "1.0") == 1
