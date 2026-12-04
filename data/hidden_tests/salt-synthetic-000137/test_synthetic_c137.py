"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.zfs import from_bool


def test_regression_yes_is_true():
    assert from_bool("yes") is True


def test_preservation_other_values():
    assert from_bool("on") is True
    assert from_bool("off") is False
    assert from_bool("no") is False
    assert from_bool("none") is None
    assert from_bool("lz4") == "lz4"
