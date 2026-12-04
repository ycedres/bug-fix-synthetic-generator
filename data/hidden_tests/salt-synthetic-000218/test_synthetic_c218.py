"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.elasticsearch_return import _convert_keys


def test_regression_dots_become_underscores():
    assert _convert_keys({"pkg.installed": 1}) == {"_orig_key": "pkg.installed", "pkg_installed": 1}


def test_preservation_plain_keys_lists_scalars():
    assert _convert_keys({"a": [{"b": 1}, 2]}) == {"a": [{"b": 1}, 2]}
    assert _convert_keys("x") == "x"
