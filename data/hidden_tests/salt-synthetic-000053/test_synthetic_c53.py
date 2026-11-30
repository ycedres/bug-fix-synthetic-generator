"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictupdate import merge_recurse


def test_regression_merge_lists_aggregates():
    merged = merge_recurse({"a": [1]}, {"a": [2]}, merge_lists=True)
    assert merged["a"] == [1, 2]


def test_preservation_default_and_nested():
    assert merge_recurse({"a": [1]}, {"a": [2]}) == {"a": [2]}
    assert merge_recurse({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }
