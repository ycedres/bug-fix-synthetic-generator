"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.path import join


def test_regression_absolute_later_part():
    assert join("/a", "/b") == "/a/b"


def test_preservation_relative_and_empty():
    assert join("a", "b") == "a/b"
    assert join("/a", "b") == "/a/b"
    assert join() == ""
