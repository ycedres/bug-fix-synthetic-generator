"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.highstate_return import _lookup_style


def test_regression_element_style_included():
    assert _lookup_style("table", ["failed"]) == "border-collapse:collapse;width:100%;color:red;"


def test_preservation_class_styles():
    assert _lookup_style("nosuchelement", ["failed", "unchanged"]) == "color:red;color:blue;"
    assert _lookup_style("nosuchelement", []) == ""
