"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.zonecfg import _parse_value


def test_regression_list_notation():
    assert _parse_value("[a,b]") == ["a", "b"]


def test_preservation_scalars_and_dicts():
    assert _parse_value(True) == "true"
    assert _parse_value("42") == 42
    assert _parse_value("false") is False
    assert _parse_value("(name=net0,mtu=1500)") == {"name": "net0", "mtu": 1500}
