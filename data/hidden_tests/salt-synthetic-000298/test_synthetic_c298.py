"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import datetime

from salt.states.github import _member_violates_mfa

DEADLINE = datetime.datetime(2024, 1, 1)


def test_regression_member_past_deadline():
    result = _member_violates_mfa("Octo", {}, DEADLINE, {"octo"})
    assert result is True


def test_preservation_exempt_and_compliant():
    assert _member_violates_mfa("octo", {"mfa_exempt": True}, DEADLINE, {"octo"}) is False
    assert _member_violates_mfa("hubot", {}, DEADLINE, {"octo"}) is False
