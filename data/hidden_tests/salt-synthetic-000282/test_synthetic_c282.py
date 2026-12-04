"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.grafana4_dashboard import _ensure_panel_ids


def test_regression_ids_unique_within_row():
    dash = {"rows": [{"panels": [{"title": "cpu"}, {"title": "mem"}]}]}
    _ensure_panel_ids(dash)
    assert [p["id"] for p in dash["rows"][0]["panels"]] == [1, 2]


def test_preservation_one_panel_per_row():
    dash = {"rows": [{"panels": [{"title": "cpu"}]}, {"panels": [{"title": "mem"}]}]}
    _ensure_panel_ids(dash)
    assert [r["panels"][0]["id"] for r in dash["rows"]] == [1, 2]
    _ensure_panel_ids({})
