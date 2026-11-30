"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.url import create


def test_regression_forward_slash_preserved():
    assert create("a/b").endswith("a/b") is True


def test_preservation_no_separator_and_saltenv():
    assert create("a") == "salt://a"
    assert create("a", "prod") == "salt://a?saltenv=prod"
