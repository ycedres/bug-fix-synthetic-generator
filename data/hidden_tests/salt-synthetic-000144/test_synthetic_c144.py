"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.oset import OrderedSet


def test_regression_order_matters_between_ordered_sets():
    same = OrderedSet(["a", "b"]) == OrderedSet(["b", "a"])
    assert same is False


def test_preservation_equality_cases():
    assert OrderedSet(["a", "b"]) == OrderedSet(["a", "b"])
    assert OrderedSet(["a", "b"]) != OrderedSet(["a"])
    assert OrderedSet(["a", "b"]) == {"b", "a"}
    assert (OrderedSet(["a"]) == 5) is False
