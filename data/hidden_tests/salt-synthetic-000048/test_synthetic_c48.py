"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.itertools import split


def test_regression_empty_field_kept():
    assert list(split("a,,b", sep=",")) == ["a", "", "b"]


def test_preservation_whitespace_and_trailing_sep():
    assert list(split("a b")) == ["a", "b"]
    assert list(split("a,", sep=",")) == ["a"]
