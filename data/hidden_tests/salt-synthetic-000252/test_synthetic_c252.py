"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.zonecfg import _clean_message


def test_regression_prefix_removed():
    assert _clean_message("zonecfg: invalid property") == "invalid property"


def test_preservation_line_markers_and_plain():
    assert _clean_message("On line 1:\nsyntax error") == "syntax error"
    assert _clean_message("resource added") == "resource added"
