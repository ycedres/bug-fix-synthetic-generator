"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dicttrim import trim_dict


def test_regression_nested_dict_trimmed_inside():
    data = {"a": "b", "n": {"small": "x", "big": "x" * 10000}}
    out = trim_dict(data, 100)
    assert out["n"] == {"small": "x", "big": "VALUE_TRIMMED"}


def test_preservation_small_dict_unchanged():
    assert trim_dict({"a": "b"}, 1000) == {"a": "b"}


def test_preservation_flat_large_value_trimmed():
    assert trim_dict({"a": "b", "c": "x" * 10000}, 100) == {"a": "b", "c": "VALUE_TRIMMED"}
