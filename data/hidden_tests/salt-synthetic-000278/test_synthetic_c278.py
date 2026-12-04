"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.rsync import _get_changes


def test_regression_header_not_a_copied_file():
    ret = _get_changes("building file list ... done\n\nsent 10 bytes  received 2 bytes")
    assert ret["copied"] == "N/A"


def test_preservation_deleted_files():
    out = "building file list ... done\ndeleting a.txt\n\nsent 10 bytes  received 2 bytes"
    assert _get_changes(out)["deleted"] == "a.txt"
