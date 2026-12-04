"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.systemd_service import _strip_scope


def test_regression_scope_line_removed():
    msg = "Running scope as unit: run-r1.scope\nFailed to start nginx.service"
    assert _strip_scope(msg) == "Failed to start nginx.service"


def test_preservation_plain_messages():
    assert _strip_scope("Unit foo.service not found.\n") == "Unit foo.service not found."
    assert _strip_scope("") == ""
