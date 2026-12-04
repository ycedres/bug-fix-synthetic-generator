"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.oset import OrderedSet


def test_regression_later_indexes_shift_down():
    s = OrderedSet(["a", "b", "c", "d"])
    s.discard("b")
    assert s.index("d") == 2


def test_preservation_items_and_missing_keys():
    s = OrderedSet(["a", "b", "c"])
    s.discard("zzz")
    assert list(s) == ["a", "b", "c"]
    s.discard("c")
    assert list(s) == ["a", "b"]
    assert "c" not in s
