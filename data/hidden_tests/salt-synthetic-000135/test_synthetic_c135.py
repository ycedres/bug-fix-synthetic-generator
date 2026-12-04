"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.aggregation import aggregate


def test_regression_sequences_merge_new_items():
    assert aggregate(["a", "b"], ["b", "c"], True) == ["a", "b", "c"]


def test_preservation_maps_and_scalars():
    assert aggregate("first", "second") == "second"
    assert aggregate({"a": 1}, {"b": 2}, True) == {"a": 1, "b": 2}
    assert aggregate({"a": 1}, {"a": 2}) == {"a": 2}
