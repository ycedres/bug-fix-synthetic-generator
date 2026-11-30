"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.url import parse


def test_regression_saltenv_returned():
    assert parse("salt://a?saltenv=prod")[1] == "prod"


def test_preservation_no_saltenv_and_env_ignored():
    assert parse("salt://a") == ("a", None)
    assert parse("http://example.com") == ("http://example.com", None)
    assert parse("salt://a?env=prod") == ("a", None)
