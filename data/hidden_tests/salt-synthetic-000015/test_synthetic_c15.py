"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.args import parse_input


def test_regression_no_parse_keeps_string():
    args, kwargs = parse_input(["count=1"], condition=False, no_parse=("count",))
    assert kwargs["count"] == "1"


def test_regression_default_yaml_decoding():
    args, kwargs = parse_input(["count=1"], condition=False)
    assert kwargs["count"] == 1


def test_preservation_positional_args():
    args, kwargs = parse_input(["one", "two"], condition=False)
    assert args == ["one", "two"]
    assert kwargs == {}
