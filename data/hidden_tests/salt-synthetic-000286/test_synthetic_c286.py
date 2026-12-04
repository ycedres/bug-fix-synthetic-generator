"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.reg import _parse_key


def test_regression_hive_first():
    assert _parse_key("HKLM\\SOFTWARE\\Salt") == ("HKLM", "SOFTWARE\\Salt")


def test_preservation_hive_only():
    assert _parse_key("HKCU") == ("HKCU", "")
