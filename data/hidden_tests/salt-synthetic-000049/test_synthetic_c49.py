"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from datetime import timedelta

from salt.utils.dateutils import total_seconds


def test_regression_one_day():
    assert total_seconds(timedelta(days=1)) == 86400


def test_preservation_seconds_and_microseconds():
    assert total_seconds(timedelta(seconds=90)) == 90
    assert total_seconds(timedelta(microseconds=500000)) == 0.5
