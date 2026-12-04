"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.serializers.keyvalue import deserialize


def test_regression_value_containing_separator():
    assert deserialize("OPTS=--level=3") == {"OPTS": "--level=3"}


def test_preservation_simple_lines_and_bytes():
    assert deserialize("A=1\nB=2") == {"A": "1", "B": "2"}
    assert deserialize(b"A=1") == {"A": "1"}
    assert deserialize("A: 1", separator=": ") == {"A": "1"}
