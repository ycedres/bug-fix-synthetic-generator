"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.selinux import _refine_mode


def test_regression_zero_is_permissive():
    assert _refine_mode(0) == "Permissive"


def test_preservation_named_modes():
    assert _refine_mode("enforcing") == "Enforcing"
    assert _refine_mode(1) == "Enforcing"
    assert _refine_mode("Permissive") == "Permissive"
    assert _refine_mode("off") == "Permissive"
    assert _refine_mode("disabled") == "Disabled"
    assert _refine_mode("weird") == "unknown"
