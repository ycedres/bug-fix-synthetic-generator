"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.functools import parse_function


def test_regression_dicts_become_kwargs():
    assert parse_function(["a", {"k": 1}]) == {"args": ["a"], "kwargs": {"k": 1}}


def test_preservation_plain_args():
    assert parse_function([]) == {"args": [], "kwargs": {}}
    assert parse_function(["a", 2]) == {"args": ["a", 2], "kwargs": {}}
