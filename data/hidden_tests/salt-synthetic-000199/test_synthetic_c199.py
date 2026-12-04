"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.nxos import _parse_config_result


def test_regression_commands_stripped():
    data = [["interface Eth1/1 ", " shutdown"], ["ok"]]
    assert _parse_config_result(data) == ["interface Eth1/1 ; shutdown", "ok"]


def test_preservation_result_shapes():
    assert _parse_config_result([["a"], [{"x": "1", "y": "2"}]]) == ["a", "12"]
    assert _parse_config_result([["a", "b"], "done"]) == ["a ; b", "done"]
