"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.pip import _format_env_vars


def test_regression_non_string_key():
    assert _format_env_vars({1: "yes"}) == {"1": "yes"}


def test_preservation_string_keys():
    assert _format_env_vars({"PIP_TIMEOUT": 60}) == {"PIP_TIMEOUT": "60"}
    assert _format_env_vars({}) == {}
