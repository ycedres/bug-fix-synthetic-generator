"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.neutron_secgroup_rule import _rule_compare


def test_regression_extra_keys_ignored():
    existing = {"id": "6c1d", "protocol": "tcp", "port_range_min": 22}
    wanted = {"protocol": "tcp", "port_range_min": 22}
    assert _rule_compare(existing, wanted) is True


def test_preservation_same_keys():
    assert _rule_compare({"protocol": "tcp"}, {"protocol": "tcp"}) is True
    assert _rule_compare({"protocol": "tcp"}, {"protocol": "udp"}) is False
