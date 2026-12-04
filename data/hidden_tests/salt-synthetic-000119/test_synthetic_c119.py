"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import time
from datetime import datetime

from salt.utils.timeutil import get_timestamp_at


def _minutes_from_now(ts):
    now = time.mktime(datetime.utcnow().timetuple())
    return round((ts - now) / 60)


def test_regression_hours_and_minutes_string():
    assert _minutes_from_now(get_timestamp_at(time_in="1h30m")) == 90


def test_preservation_minutes_and_timestamps():
    assert _minutes_from_now(get_timestamp_at(time_in=45)) == 45
    assert _minutes_from_now(get_timestamp_at(time_in="20m")) == 20
    assert get_timestamp_at(time_at=1700000000) == 1700000000
