"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.path import sanitize_win_path


def test_regression_star_replaced():
    assert sanitize_win_path("a*b") == "a_b"


def test_preservation_other_illegal():
    assert sanitize_win_path("a<b") == "a_b"
    assert sanitize_win_path("a?b") == "a_b"
    assert sanitize_win_path("abc") == "abc"
