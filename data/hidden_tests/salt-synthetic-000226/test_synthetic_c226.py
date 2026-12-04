"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.sentry_return import _ret_is_not_error


def test_regression_successful_state_run():
    ret = {"return": {"pkg_|-vim_|-vim_|-installed": {"result": True}}}
    ok = _ret_is_not_error(ret)
    assert ok is True


def test_preservation_non_state_returns():
    assert _ret_is_not_error({"success": True, "return": "pong"}) is True
    assert _ret_is_not_error({"success": False, "return": "boom"}) is False
