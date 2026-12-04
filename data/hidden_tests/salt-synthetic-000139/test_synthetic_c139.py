"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.configcomparer import compare_and_update_config


def test_regression_nested_key_path():
    changes = {}
    compare_and_update_config({"a": {"b": 1}}, {"a": {"b": 2}}, changes)
    assert changes == {"a.b": {"new": 1, "old": 2}}


def test_preservation_top_level_and_list_paths():
    changes = {}
    assert compare_and_update_config({"x": 1}, {"x": 2, "y": 3}, changes) == {"x": 1, "y": 3}
    assert changes == {"x": {"new": 1, "old": 2}}
    changes = {}
    compare_and_update_config(["a", "b"], ["a"], changes, namespace="ports")
    assert changes == {"ports[1]": {"new": "b", "old": None}}
