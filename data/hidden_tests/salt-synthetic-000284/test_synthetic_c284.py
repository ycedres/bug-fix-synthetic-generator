"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.kmod import _append_comment


def test_regression_no_blank_line():
    ret = _append_comment({"comment": "Loaded kernel module bonding\n"}, "Persisted")
    assert ret["comment"] == "Loaded kernel module bonding\nPersisted"


def test_preservation_empty_and_plain():
    assert _append_comment({"comment": ""}, "Persisted")["comment"] == "Persisted"
    assert _append_comment({"comment": "Loaded"}, "Persisted")["comment"] == "Loaded\nPersisted"
