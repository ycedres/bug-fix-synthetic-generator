"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.configcomparer import compare_and_update_config


def test_regression_extra_list_items_trimmed():
    changes = {}
    assert compare_and_update_config(["a"], ["a", "b", "c"], changes) == ["a"]


def test_preservation_growing_lists_and_scalars():
    changes = {}
    assert compare_and_update_config(["a", "b"], ["a"], changes) == ["a", "b"]
    assert changes == {"[1]": {"new": "b", "old": None}}
    changes = {}
    assert compare_and_update_config("x", "y", changes) == "x"
    assert changes == {"": {"new": "x", "old": "y"}}
