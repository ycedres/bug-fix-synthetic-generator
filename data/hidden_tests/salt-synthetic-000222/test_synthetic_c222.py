"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.pillar.stack import _cleanup


def test_regression_list_strategy_marker_removed():
    assert _cleanup([{"__": "overwrite"}, "x"]) == ["x"]


def test_preservation_dicts_and_plain_lists():
    assert _cleanup({"__": "merge-last", "a": {"__": "overwrite", "b": 1}}) == {"a": {"b": 1}}
    assert _cleanup(["x", "y"]) == ["x", "y"]
    assert _cleanup(None) is None
