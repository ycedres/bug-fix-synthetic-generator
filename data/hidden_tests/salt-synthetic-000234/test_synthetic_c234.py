"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.rabbitmq import _format_response


def test_regression_nonzero_retcode_raises():
    with pytest.raises(CommandExecutionError):
        _format_response({"retcode": 2, "stderr": "", "stdout": ""}, "Added")


def test_preservation_success_and_string_responses():
    assert _format_response({"retcode": 0, "stderr": "", "stdout": "done"}, "Added") == {"Added": "done"}
    assert _format_response("ok", "Set") == {"Set": "ok"}
    with pytest.raises(CommandExecutionError):
        _format_response({"retcode": 1, "stderr": "boom", "stdout": ""}, "Added")
