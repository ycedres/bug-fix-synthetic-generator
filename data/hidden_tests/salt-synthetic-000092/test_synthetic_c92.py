"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.itertools import split


def test_regression_whitespace_last_value():
    assert list(split("a b")) == ["a", "b"]


def test_preservation_explicit_sep_and_empty():
    assert list(split("a,b", sep=",")) == ["a", "b"]
    assert list(split("")) == []
