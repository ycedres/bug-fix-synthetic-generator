"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.grains import make_hashable


def test_regression_nested_lists():
    result = make_hashable([{"a": 1}, [{"b": 2}]])
    assert sorted(sorted(item) for item in result) == [["a"], ["b"]]


def test_preservation_flat_list():
    assert make_hashable([{"a": 1}, {"b": 2}]) == {frozenset({"a"}), frozenset({"b"})}
    assert make_hashable([]) == set()
