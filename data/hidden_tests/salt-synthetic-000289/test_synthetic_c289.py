"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.module import _get_dict_result


def test_regression_later_success_does_not_hide_failure():
    result = _get_dict_result({"first": {"result": False}, "second": {"result": True}})
    assert result is False


def test_preservation_simple_cases():
    assert _get_dict_result({"retcode": 1}) is False
    assert _get_dict_result({"first": {"result": True}}) is True
    assert _get_dict_result({"first": {"result": True}, "second": {"result": False}}) is False
