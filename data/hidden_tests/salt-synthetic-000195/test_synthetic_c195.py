"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from datetime import datetime

from salt.modules.mac_shadow import _convert_to_datetime

FMT = "%Y-%m-%d %H:%M:%S"


def test_regression_fractional_timestamp_string():
    assert _convert_to_datetime("1700000000.5") == datetime.fromtimestamp(1700000000.5).strftime(FMT)


def test_preservation_numbers_and_invalid():
    assert _convert_to_datetime(1700000000) == datetime.fromtimestamp(1700000000).strftime(FMT)
    assert _convert_to_datetime("abc") == "Invalid Timestamp"
    assert _convert_to_datetime(None) == "Invalid Timestamp"
