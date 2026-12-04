"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.zpool import _clean_vdev_config


def _dev(**extra):
    d = {"state": "ONLINE", "read": "0", "write": "0", "cksum": "0"}
    d.update(extra)
    return d


def test_regression_status_counters_ignored():
    config = {"tank": _dev(**{"mirror-0": _dev(sda=_dev(), sdb=_dev())})}
    assert _clean_vdev_config(config) == {"tank": {"mirror-0": ["sda", "sdb"]}}


def test_preservation_tree_without_checksums():
    config = {"tank": {"state": "ONLINE", "sda": {"state": "ONLINE"}}}
    assert _clean_vdev_config(config) == {"tank": ["sda"]}
