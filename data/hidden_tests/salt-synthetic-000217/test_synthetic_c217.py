"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.job import get_retcode


def test_regression_false_return_is_failure():
    assert get_retcode(False) == 1


def test_preservation_dict_and_other_returns():
    assert get_retcode({"retcode": 2}) == 2
    assert get_retcode({"retcode": 0}) == 0
    assert get_retcode("output") == 0
    assert get_retcode(None) == 0
