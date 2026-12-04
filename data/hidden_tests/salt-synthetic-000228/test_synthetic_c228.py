"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.beacons.avahi_announce import _enforce_txt_record_maxlen


def test_regression_truncated_record_fits():
    key = "kernel"
    value = _enforce_txt_record_maxlen(key, "v" * 300)
    total = len(key) + 1 + len(value)
    assert total == 255


def test_preservation_short_values():
    assert _enforce_txt_record_maxlen("os", "linux") == "linux"
    assert _enforce_txt_record_maxlen("k", "v" * 253) == "v" * 253
