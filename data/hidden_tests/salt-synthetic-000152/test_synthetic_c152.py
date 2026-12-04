"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.serializers.keyvalue import deserialize


def test_regression_quoting_false_dequotes():
    assert deserialize('A="x y"', quoting=False) == {"A": "x y"}


def test_preservation_default_keeps_quotes():
    assert deserialize('A="x y"') == {"A": '"x y"'}
    assert deserialize("A=plain", quoting=False) == {"A": "plain"}
