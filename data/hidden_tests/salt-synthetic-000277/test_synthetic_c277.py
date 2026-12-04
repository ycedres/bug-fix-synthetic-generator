"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.disk import _validate_int


def test_regression_unit_stripped():
    assert _validate_int("percent", "50%", (0, 100)) == (50, "")


def test_preservation_plain_values():
    assert _validate_int("percent", " 50 ", (0, 100)) == (50, "")
    assert _validate_int("percent", 75, (0, 100)) == (75, "")
    assert _validate_int("percent", "abc", (0, 100))[1] == "percent must be an integer "
