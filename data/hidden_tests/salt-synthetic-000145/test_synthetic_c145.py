"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.oset import OrderedSet


def test_regression_slice_returns_ordered_set():
    s = OrderedSet(["a", "b", "c"])
    assert type(s[0:2]).__name__ == "OrderedSet"


def test_preservation_int_full_and_fancy_indexing():
    s = OrderedSet(["a", "b", "c"])
    assert s[1] == "b"
    assert s[:] is s
    assert list(s[[0, 2]]) == ["a", "c"]
