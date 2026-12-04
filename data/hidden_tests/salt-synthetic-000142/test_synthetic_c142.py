"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.oset import OrderedSet


def test_regression_index_of_second_item():
    assert OrderedSet(["a", "b"]).index("b") == 1


def test_preservation_order_and_dedup():
    s = OrderedSet(["a", "b", "a"])
    assert list(s) == ["a", "b"]
    assert len(s) == 2
    assert "a" in s
