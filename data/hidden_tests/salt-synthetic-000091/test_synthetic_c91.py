"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.args import parse_input


def test_regression_positional_yaml_decoding():
    args, kwargs = parse_input(["1"], condition=False)
    assert args == [1]


def test_preservation_kwargs_and_text():
    args, kwargs = parse_input(["a=1"], condition=False)
    assert kwargs == {"a": 1}
    args, kwargs = parse_input(["text"], condition=False)
    assert args == ["text"]
