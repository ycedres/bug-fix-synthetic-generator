"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.publish import _parse_args


def test_regression_scalar_wrapped_in_list():
    assert _parse_args("web1") == ["web1"]


def test_preservation_lists_and_none():
    assert _parse_args("[1, 2]") == [1, 2]
    assert _parse_args(None) == []
