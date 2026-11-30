"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import datetime

from salt.utils.dateutils import strftime


def test_regression_custom_format():
    value = datetime.datetime(2002, 12, 25, 12, 0, 0)
    assert strftime(value, "%H:%M") == "12:00"


def test_preservation_default():
    assert strftime(datetime.datetime(2002, 12, 25)) == "2002-12-25"
