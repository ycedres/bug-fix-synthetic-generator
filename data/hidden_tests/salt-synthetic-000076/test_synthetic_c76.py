"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.yamldumper import dump


def test_regression_simple_mapping_flow_style():
    assert dump({"a": 1}).strip().startswith("{") is True


def test_preservation_explicit_flow_styles():
    assert dump({"a": 1}, default_flow_style=True).strip().startswith("{") is True
    assert dump({"a": 1}, default_flow_style=False).strip().startswith("a: 1") is True
