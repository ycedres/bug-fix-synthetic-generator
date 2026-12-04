"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.aggregation import mark


def test_regression_tuple_becomes_sequence_of_items():
    assert mark(("a", "b")) == ["a", "b"]


def test_preservation_lists_dicts_scalars():
    assert mark(["a"]) == ["a"]
    assert mark("a") == ["a"]
    assert mark({"k": 1}) == {"k": 1}
