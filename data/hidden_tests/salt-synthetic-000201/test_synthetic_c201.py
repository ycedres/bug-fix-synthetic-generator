"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.cabal import _parse_pkg_string


def test_regression_leading_whitespace():
    assert _parse_pkg_string(" foo-1.0") == ("foo", "-", "1.0")


def test_preservation_plain_names():
    assert _parse_pkg_string("foo-1.0") == ("foo", "-", "1.0")
    assert _parse_pkg_string("foo") == ("foo", "", "")
    assert _parse_pkg_string("foo- 2.1 ") == ("foo", "-", "2.1")
