"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.panos import _build_members


def test_regression_all_members():
    assert _build_members(["tcp-443", "tcp-8443"]) == "<member>tcp-443</member><member>tcp-8443</member>"


def test_preservation_single_member():
    assert _build_members(["tcp-443"]) == "<member>tcp-443</member>"
    assert _build_members("tcp-443") == "<member>tcp-443</member>"
    assert _build_members(["x", "any"], anycheck=True) == "<member>any</member>"
