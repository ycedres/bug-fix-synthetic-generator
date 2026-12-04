"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import time
from datetime import datetime

from salt.utils.timeutil import get_timestamp_at


def _ts(text, fmt):
    return time.mktime(datetime.strptime(text, fmt).timetuple())


def test_regression_hour_with_am_pm():
    assert get_timestamp_at(time_at="1pm") == _ts("1pm", "%I%p")


def test_preservation_other_formats():
    assert get_timestamp_at(time_at="18h30") == _ts("18h30", "%Hh%M")
    assert get_timestamp_at(time_at="1:20am") == _ts("1:20am", "%I:%M%p")
    assert get_timestamp_at(time_at=1700000000) == 1700000000
