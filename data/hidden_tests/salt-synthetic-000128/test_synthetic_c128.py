"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.zfs import _property_normalize_name


def test_regression_user_property_keeps_at_sign():
    assert _property_normalize_name("userquota@bob") == "userquota@"


def test_preservation_plain_names():
    assert _property_normalize_name("compression") == "compression"
    assert _property_normalize_name("used") == "used"
