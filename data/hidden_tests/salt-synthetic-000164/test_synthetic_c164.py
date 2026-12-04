"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.fsutils import _blkid_output


def test_regression_type_kept_without_filter():
    out = "DEVNAME=/dev/sda1\nUUID=abc\nTYPE=ext4\n"
    assert _blkid_output(out) == {"/dev/sda1": {"uuid": "abc", "type": "ext4"}}


def test_preservation_devices_without_type():
    out = "DEVNAME=/dev/sdb\nUUID=x1\n\nDEVNAME=/dev/sdc\nUUID=x2\n"
    assert _blkid_output(out) == {"/dev/sdb": {"uuid": "x1"}, "/dev/sdc": {"uuid": "x2"}}
    assert _blkid_output("") == {}
