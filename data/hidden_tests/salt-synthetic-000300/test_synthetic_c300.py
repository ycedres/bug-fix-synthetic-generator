"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.chef import _has_changes


def test_regression_zero_updates():
    result = _has_changes("Starting Chef Infra Client\nChef Infra Client finished, 0/12 resources updated in 05 seconds")
    assert result is False


def test_preservation_updates():
    assert _has_changes("Chef Infra Client finished, 3/12 resources updated in 05 seconds") is True
    assert _has_changes("Infra Phase complete, 1/4 resources updated in 2 seconds") is True
