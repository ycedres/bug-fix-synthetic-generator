"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.module import _get_dict_result


def test_regression_negative_retcode():
    result = _get_dict_result({"retcode": -9})
    assert result is False


def test_preservation_zero_and_positive():
    assert _get_dict_result({"retcode": 0}) is True
    assert _get_dict_result({"retcode": 2}) is False
    assert _get_dict_result({"result": False}) is False
