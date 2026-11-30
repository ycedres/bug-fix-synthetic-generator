"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.args import parse_input


def test_regression_kwarg_is_extracted():
    args, kwargs = parse_input(["foo=bar"], condition=False)
    assert kwargs.get("foo") == "bar"


def test_regression_positional_args_survive():
    args, kwargs = parse_input(["one", "two"], condition=False)
    assert args == ["one", "two"]


def test_preservation_kwarg_dict_marker():
    args, kwargs = parse_input([{"__kwarg__": True, "a": 1}], condition=False)
    assert kwargs == {"a": 1}


def test_preservation_empty_input():
    assert parse_input([], condition=False) == ([], {})
