"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jinja import lst_avg


def test_regression_fractional_average():
    assert lst_avg([1, 2]) == 1.5


def test_preservation_whole_and_scalar():
    assert lst_avg([2, 4]) == 3.0
    assert lst_avg([1, 2, 3]) == 2.0
    assert lst_avg(3) == 3.0
