"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.glassfish import _json_to_unicode


def test_regression_nested_dict():
    assert _json_to_unicode({"properties": {"enabled": True}}) == {"properties": {"enabled": "true"}}


def test_preservation_flat_values():
    assert _json_to_unicode({"enabled": True, "name": "jdbc/app", "size": 8}) == {
        "enabled": "true", "name": "jdbc/app", "size": "8",
    }
