"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.makeconf import _make_set


def test_regression_string_split_into_words():
    assert sorted(_make_set("-O2 -pipe")) == ["-O2", "-pipe"]


def test_preservation_none_lists_and_tuples():
    assert _make_set(None) == set()
    assert sorted(_make_set(["b", "a", "a"])) == ["a", "b"]
    assert sorted(_make_set(("x", "y"))) == ["x", "y"]
