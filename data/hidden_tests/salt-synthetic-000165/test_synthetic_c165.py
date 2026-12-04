"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.utils.fsutils import _verify_run


def test_regression_success_with_warnings():
    assert _verify_run({"retcode": 0, "stderr": "warning: partition table outdated"}) is None


def test_preservation_failures_raise():
    assert _verify_run({"retcode": 0, "stderr": ""}) is None
    with pytest.raises(CommandExecutionError):
        _verify_run({"retcode": 1, "stderr": "boom"}, cmd="blkid")
