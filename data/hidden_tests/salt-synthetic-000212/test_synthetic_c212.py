"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.selinux import _refine_value


def test_regression_python_booleans():
    assert _refine_value(True) == "on"


def test_preservation_lowercase_and_numbers():
    assert _refine_value(1) == "on"
    assert _refine_value("off") == "off"
    assert _refine_value("no") == "off"
    assert _refine_value("maybe") is None
