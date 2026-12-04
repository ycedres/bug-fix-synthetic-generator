"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.zfs import to_bool


def test_regression_true_is_on():
    assert to_bool(True) == "on"
    assert to_bool("yes") == "on"
    assert to_bool(False) == "off"


def test_preservation_none_and_other_values():
    assert to_bool(None) == "none"
    assert to_bool("none") == "none"
    assert to_bool("lz4") == "lz4"
