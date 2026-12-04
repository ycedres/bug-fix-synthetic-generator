"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.elasticsearch_return import _convert_keys


def test_regression_dicts_in_lists():
    assert _convert_keys({"changes": [{"pkg.installed": "nginx"}]}) == {
        "changes": [{"_orig_key": "pkg.installed", "pkg_installed": "nginx"}]
    }


def test_preservation_nested_dicts_and_scalars():
    assert _convert_keys({"a": {"b.c": 1}}) == {"a": {"_orig_key": "b.c", "b_c": 1}}
    assert _convert_keys([1, "x"]) == [1, "x"]
    assert _convert_keys(5) == 5
