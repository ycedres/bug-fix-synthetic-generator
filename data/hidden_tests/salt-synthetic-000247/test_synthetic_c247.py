"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dicttrim import trim_dict


def test_regression_small_values_kept():
    result = trim_dict({"a": "b", "c": "x" * 10000}, 100)
    assert result["a"] == "b"
    assert result["c"] == "VALUE_TRIMMED"


def test_preservation_dict_under_limit():
    assert trim_dict({"a": "b"}, 10000) == {"a": "b"}
