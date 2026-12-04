"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.supervisord import _is_stopped_state


def test_regression_backoff_is_stopped():
    assert _is_stopped_state("BACKOFF")


def test_preservation_other_states():
    assert _is_stopped_state("STOPPED")
    assert _is_stopped_state("FATAL")
    assert not _is_stopped_state("RUNNING")
    assert not _is_stopped_state("STARTING")
