"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.probes import _expand_probes


def test_regression_test_defaults_win():
    probes = {"dns": {"defaults": {"probe_count": 10},
                      "t1": {"defaults": {"probe_count": 15}, "target": "192.0.2.53"}}}
    ret = _expand_probes(probes, {"probe_count": 5})
    assert ret["dns"]["t1"]["probe_count"] == 15


def test_preservation_probe_and_general_defaults():
    probes = {"dns": {"defaults": {"probe_count": 10}, "t1": {"target": "192.0.2.53"}}}
    assert _expand_probes(probes, {"probe_count": 5, "test_interval": 3}) == {
        "dns": {"t1": {"probe_count": 10, "test_interval": 3, "target": "192.0.2.53"}}
    }
