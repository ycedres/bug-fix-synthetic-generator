"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.zfs import _property_detect_type


def test_regression_yes_no_properties():
    assert _property_detect_type("readonly", "yes | no") == "bool_alt"


def test_preservation_other_types():
    assert _property_detect_type("atime", "on | off") == "bool"
    assert _property_detect_type("quota", "<size> | none") == "size"
    assert _property_detect_type("copies", "1 | 2 | 3") == "numeric"
    assert _property_detect_type("mountpoint", "<path> | legacy | none") == "str"
