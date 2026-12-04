"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.bigip import _strip_key


def test_regression_dicts_inside_lists():
    data = {"name": "vs1", "members": [{"name": "m1", "generation": 5}]}
    result = _strip_key(data, "generation")
    assert result["members"][0]["generation"] is None


def test_preservation_top_level_and_nested_dict():
    data = {"generation": 3, "profile": {"generation": 4, "name": "http"}}
    assert _strip_key(data, "generation") == {"generation": None, "profile": {"generation": None, "name": "http"}}
