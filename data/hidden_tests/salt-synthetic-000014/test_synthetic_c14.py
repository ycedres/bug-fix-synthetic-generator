"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.versions import compare


def test_regression_operator_match_is_true():
    assert compare("1.0", "==", "1.0") is True
    assert compare("1.0", "<", "2.0") is True


def test_preservation_not_equal_and_invalid():
    assert compare("1.0", "!=", "2.0") is True
    assert compare("1.0", "!=", "1.0") is False
    assert compare("1.0", "INVALID", "1.0") is False
