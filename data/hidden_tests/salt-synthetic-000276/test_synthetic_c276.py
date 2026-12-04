"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.zonecfg import _parse_value


def test_regression_quoted_value_in_dict():
    assert _parse_value('(comment="web tier",name=net0)') == {"comment": "web tier", "name": "net0"}


def test_preservation_unquoted_and_scalar():
    assert _parse_value("(name=net0,mtu=1500)") == {"name": "net0", "mtu": 1500}
    assert _parse_value('"web tier"') == "web tier"
