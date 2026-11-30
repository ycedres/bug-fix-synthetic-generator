"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictupdate import update


def test_regression_nested_recursive():
    merged = update({"a": {"b": 1}}, {"a": {"c": 2}})
    assert merged["a"].get("b") == 1
    assert merged["a"].get("c") == 2


def test_preservation_flat_and_new():
    assert update({"a": 1}, {"a": 2}) == {"a": 2}
    assert update({}, {"a": 1}) == {"a": 1}
