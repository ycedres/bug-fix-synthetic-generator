"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.restconf import _compare_changes


def test_regression_new_value_is_added_line():
    diff = _compare_changes({"mtu": 1500}, {"mtu": 9000}).splitlines()
    assert "+ mtu: 9000" in diff
    assert "- mtu: 1500" in diff


def test_preservation_no_changes():
    assert _compare_changes({"mtu": 1500}, {"mtu": 1500}) == ""
