"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jinja import lst_avg


def test_regression_scalar_is_float():
    assert isinstance(lst_avg(3), float) is True


def test_preservation_list_averages():
    assert lst_avg([1, 2]) == 1.5
    assert lst_avg([2, 4]) == 3.0
