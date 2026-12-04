"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.renderers.stateconf import _local_to_abs_sid


def test_regression_nested_sls_local_id():
    assert _local_to_abs_sid(".config", "web.nginx") == "web.nginx::config"


def test_preservation_explicit_and_top_level():
    assert _local_to_abs_sid(".config", "web") == "web::config"
    assert _local_to_abs_sid(".x::y", "a.b") == "a.x::y"
