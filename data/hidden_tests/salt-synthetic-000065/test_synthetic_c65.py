"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.itertools import fnmatch_multiple


def test_regression_pattern_order():
    assert fnmatch_multiple(["foo.py", "bar.txt"], "*.py") == "foo.py"


def test_preservation_no_match_and_non_iterable():
    assert fnmatch_multiple(["foo.py"], "*.txt") is None
    assert fnmatch_multiple(5, "*.py") is None
