"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.aptpkg import _parse_selections


def test_regression_same_state_accumulates():
    assert _parse_selections("vim install\nnano install\n") == {"install": ["vim", "nano"]}


def test_preservation_distinct_states_and_list_input():
    assert _parse_selections("vim install\nnano hold") == {"install": ["vim"], "hold": ["nano"]}
    assert _parse_selections(["curl deinstall", ""]) == {"deinstall": ["curl"]}
