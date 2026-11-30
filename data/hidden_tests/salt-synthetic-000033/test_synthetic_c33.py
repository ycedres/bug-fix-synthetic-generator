"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jinja import unique


def test_regression_repeated_non_first_value_kept():
    assert unique([1, 2, 1, 2]) == [1, 2]


def test_preservation_unique_list_and_hashable():
    assert unique([1, 2, 3]) == [1, 2, 3]
    assert unique("aabb") == {"a", "b"}
