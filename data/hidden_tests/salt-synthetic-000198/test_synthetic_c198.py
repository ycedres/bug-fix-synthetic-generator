"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.openvswitch import _convert_json


def test_regression_nested_values_in_maps():
    obj = {"other_config": ["map", [["ports", ["set", ["p1", "p2"]]]]]}
    assert _convert_json(obj) == {"other_config": {"ports": ["p1", "p2"]}}


def test_preservation_sets_maps_and_scalars():
    assert _convert_json(["set", ["a", "b"]]) == ["a", "b"]
    assert _convert_json(["map", [["k", "v"]]]) == {"k": "v"}
    assert _convert_json(["uuid", "abc"]) == ["uuid", "abc"]
    assert _convert_json(5) == 5
