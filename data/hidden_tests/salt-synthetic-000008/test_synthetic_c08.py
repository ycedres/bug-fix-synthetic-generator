"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.args import split_input


def test_regression_whitespace_around_items_removed():
    assert split_input("a, b ,c") == ["a", "b", "c"]
    assert split_input("web1 , web2") == ["web1", "web2"]


def test_preservation_lists_and_non_strings():
    assert split_input(["x ", "y"]) == ["x ", "y"]
    assert split_input(5) == ["5"]


def test_preservation_compact_strings_and_mapper():
    assert split_input("a,b") == ["a", "b"]
    assert split_input("1, 2", mapper=int) == [1, 2]
