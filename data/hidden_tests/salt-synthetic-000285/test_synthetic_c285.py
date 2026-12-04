"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.panos import _build_members


def test_regression_any_among_members():
    assert _build_members(["10.0.0.0/8", "any"], anycheck=True) == "<member>any</member>"


def test_preservation_other_cases():
    assert _build_members(["any"], anycheck=True) == "<member>any</member>"
    assert _build_members(["a", "any"]) == "<member>a</member><member>any</member>"
    assert _build_members("web") == "<member>web</member>"
