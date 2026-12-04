"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.value import xor


def test_regression_two_true_values():
    assert xor(True, True) is False


def test_preservation_basic_cases():
    assert xor() is False
    assert xor(1) is True
    assert xor(0, 0) is False
    assert xor(1, 0) is True
    assert xor(0, "a") is True
