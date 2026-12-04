"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.grafana4_dashboard import _stripped


def test_regression_empty_values_removed():
    assert _stripped({"description": "", "title": "web", "version": 0}) == {"title": "web"}


def test_preservation_none_and_truthy():
    assert _stripped({"title": "web", "folder": None, "tags": ["a"]}) == {"title": "web", "tags": ["a"]}
