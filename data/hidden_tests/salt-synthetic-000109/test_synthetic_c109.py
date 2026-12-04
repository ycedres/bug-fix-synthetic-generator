"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.find import path_depth


def test_regression_dot_components_not_counted():
    assert path_depth("a/./b") == 2
    assert path_depth("a/../b") == 2


def test_preservation_plain_paths():
    assert path_depth("/a/b/c") == 3
    assert path_depth("a/b") == 2
    assert path_depth("/") == 0
