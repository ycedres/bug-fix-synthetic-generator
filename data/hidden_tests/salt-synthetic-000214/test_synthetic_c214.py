"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.statuspage import _clear_dict


def test_regression_falsy_values_kept():
    props = {"name": "api", "position": 0, "showcase": False, "description": None}
    assert _clear_dict(props) == {"name": "api", "position": 0, "showcase": False}


def test_preservation_none_removed():
    assert _clear_dict({"name": "api", "description": None}) == {"name": "api"}
    assert _clear_dict({}) == {}
