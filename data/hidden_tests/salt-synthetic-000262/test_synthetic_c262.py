"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.disk import _validate_int


def test_regression_lower_limit_inclusive():
    assert _validate_int("percent", "0%", (0, 100)) == (0, "")


def test_preservation_inside_outside_invalid():
    assert _validate_int("percent", "50%", (0, 100)) == (50, "")
    assert _validate_int("percent", 100, (0, 100)) == (100, "")
    assert _validate_int("percent", 150, (0, 100))[1] == "percent must be in the range [0, 100] "
    assert _validate_int("percent", "abc", (0, 100))[1] == "percent must be an integer "
