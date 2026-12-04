"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.pillar.git_pillar import _extract_key_val


def test_regression_value_with_delimiter():
    assert _extract_key_val("env=a=b") == ("env", "a=b")


def test_preservation_simple_and_custom_delimiter():
    assert _extract_key_val("foo=bar") == ("foo", "bar")
    assert _extract_key_val("root:pillar", ":") == ("root", "pillar")
