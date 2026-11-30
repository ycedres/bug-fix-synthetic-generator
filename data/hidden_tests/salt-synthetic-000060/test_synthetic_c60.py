"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.path import join


def test_regression_parent_segment_normalized():
    assert join("a", "..", "b") == "b"


def test_preservation_simple_and_empty():
    assert join("a", "b") == "a/b"
    assert join("/a", "b") == "/a/b"
    assert join() == ""
