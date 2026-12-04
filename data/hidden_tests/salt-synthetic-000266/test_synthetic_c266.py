"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.rsync import _get_changes


def test_regression_deleted_name_with_space():
    out = "building file list ... done\ndeleting old reports/q1.txt\n\nsent 10 bytes  received 2 bytes"
    assert _get_changes(out)["deleted"] == "old reports/q1.txt"


def test_preservation_simple_names():
    out = "building file list ... done\ndeleting a.txt\nnew.txt\n\nsent 10 bytes  received 2 bytes"
    ret = _get_changes(out)
    assert (ret["deleted"], ret["copied"], ret["changed"]) == ("a.txt", "new.txt", True)
    ret = _get_changes("building file list ... done\n\nsent 10 bytes  received 2 bytes")
    assert ret["changed"] is False
