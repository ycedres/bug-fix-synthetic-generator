"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.url import create


def test_regression_scheme_present():
    assert create("a").startswith("salt://") is True


def test_preservation_path_and_saltenv_parts():
    assert create("a").endswith("a") is True
    assert create("a", "prod").endswith("?saltenv=prod") is True
