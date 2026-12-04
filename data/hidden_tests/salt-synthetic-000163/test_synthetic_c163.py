"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.immutabletypes import freeze


def test_regression_member_found():
    found = "a" in freeze({"a", "b"})
    assert found is True


def test_preservation_len_and_iteration():
    s = freeze({"a", "b"})
    assert len(s) == 2
    assert sorted(s) == ["a", "b"]
