"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.url import create


def test_regression_saltenv_query_name():
    assert ("?saltenv=prod" in create("a", "prod")) is True


def test_preservation_without_saltenv_and_path():
    assert create("a") == "salt://a"
    assert create("a/b") == "salt://a/b"
