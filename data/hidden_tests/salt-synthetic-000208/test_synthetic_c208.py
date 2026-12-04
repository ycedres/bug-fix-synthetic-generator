"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.pkg import _get_comparison_spec


def test_regression_bare_version_means_equals():
    assert _get_comparison_spec("1.2.3") == ("==", "1.2.3")


def test_preservation_explicit_operators():
    assert _get_comparison_spec(">=1.0") == (">=", "1.0")
    assert _get_comparison_spec("=2.0") == ("==", "2.0")
    assert _get_comparison_spec(" <3 ") == ("<", "3")
