"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictupdate import merge


def test_regression_default_strategy_overwrites():
    assert merge({"a": 1}, {"a": 2})["a"] == 2


def test_preservation_explicit_strategies():
    assert merge({"a": 1}, {"a": 2}, strategy="list")["a"] == [1, 2]
    assert merge({"a": 1}, {"a": 2}, strategy="recurse")["a"] == 2
    assert merge({"a": 1}, {"a": 2}, strategy="overwrite")["a"] == 2
