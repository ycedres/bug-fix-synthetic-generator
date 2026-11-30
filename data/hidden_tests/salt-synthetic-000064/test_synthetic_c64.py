"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import datetime

from salt.utils.dateutils import date_cast


def test_regression_none_returns_datetime():
    assert isinstance(date_cast(None), datetime.datetime) is True


def test_preservation_datetime_identity():
    dt = datetime.datetime(2020, 1, 1)
    assert date_cast(dt) is dt
