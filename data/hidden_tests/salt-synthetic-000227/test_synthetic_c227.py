"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.returners.sentry_return import _get_message


def test_regression_public_kwargs_listed():
    ret = {"fun": "test.arg", "fun_args": ["a", {"x": 1, "__pub_jid": "1"}]}
    assert _get_message(ret) == "salt func: test.arg a x=1"


def test_preservation_no_kwargs():
    assert _get_message({"fun": "test.ping", "fun_args": []}) == "salt func: test.ping"
    assert _get_message({"fun": "cmd.run", "fun_args": ["ls", "-l"]}) == "salt func: cmd.run ls -l"
