"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.glassfish import _is_updated


def test_regression_none_equals_empty():
    assert _is_updated({"description": None, "enabled": True}, {"description": "", "enabled": True}) == {}


def test_preservation_changes_and_null():
    assert _is_updated({"enabled": "true"}, {"enabled": False}) == {"enabled": {"old": "true", "new": "false"}}
    assert _is_updated({"description": "null"}, {"description": ""}) == {}
