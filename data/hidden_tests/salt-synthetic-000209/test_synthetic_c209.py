"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.pkg import _parse_version_string


def test_regression_multiple_conditions():
    assert _parse_version_string(">=1.0,<2.0") == [(">=", "1.0"), ("<", "2.0")]


def test_preservation_single_and_empty():
    assert _parse_version_string("") == []
    assert _parse_version_string("  ") == []
    assert _parse_version_string(">=1.0") == [(">=", "1.0")]
