"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.syslog_ng import _is_reference


def test_regression_inline_definition_is_not_reference():
    result = _is_reference({"file": {"path": "/var/log/messages"}})
    assert result is False


def test_preservation_references_and_non_dicts():
    assert _is_reference({"source": "s_local"}) is True
    assert _is_reference("s_local") is False
    assert _is_reference({"a": "x", "b": "y"}) is False
