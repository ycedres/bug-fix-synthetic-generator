"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.pillar.stack import _merge_list


def test_regression_default_appends():
    assert _merge_list(["a"], ["b"]) == ["a", "b"]


def test_preservation_explicit_strategies():
    assert _merge_list(["a"], [{"__": "overwrite"}, "x"]) == ["x"]
    assert _merge_list(["a", "b"], [{"__": "remove"}, "a"]) == ["b"]
    assert _merge_list(["a"], [{"__": "merge-first"}, "b"]) == ["b", "a"]
    assert _merge_list(["a"], [{"__": "merge-last"}, "b"]) == ["a", "b"]
