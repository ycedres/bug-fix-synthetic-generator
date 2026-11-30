"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.itertools import split


def test_regression_tabs_split():
    assert len(list(split("a\tb"))) == 2


def test_preservation_spaces_and_explicit_sep():
    assert list(split("a b")) == ["a", "b"]
    assert list(split("a,b", sep=",")) == ["a", "b"]
