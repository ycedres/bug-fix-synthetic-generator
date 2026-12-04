"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.influxdb_retention_policy import convert_duration


def test_regression_days():
    assert convert_duration("2d") == "48h0m0s"


def test_preservation_weeks():
    assert convert_duration("1w") == "168h0m0s"
    assert convert_duration("3w") == "504h0m0s"
