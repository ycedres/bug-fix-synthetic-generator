"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.mongodb import _to_dict


def test_regression_json_string_parsed():
    assert _to_dict('{"name": "web"}') == {"name": "web"}


def test_preservation_objects_passed_through():
    assert _to_dict({"name": "web"}) == {"name": "web"}
    assert _to_dict([{"a": 1}]) == [{"a": 1}]
