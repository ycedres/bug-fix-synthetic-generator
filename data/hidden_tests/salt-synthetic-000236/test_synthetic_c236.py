"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.freebsdports import _normalize


def test_regression_uppercase_string():
    assert _normalize("ON") == "on"


def test_preservation_bools_and_lowercase():
    assert _normalize(True) == "on"
    assert _normalize(False) == "off"
    assert _normalize("off") == "off"
