"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.event import tagify


def test_regression_empty_prefix_skipped():
    assert tagify("abc") == "salt/abc"


def test_preservation_prefix_and_list_suffix():
    assert tagify(["20240315103000123456", "ret"], "job") == "salt/job/20240315103000123456/ret"
    assert tagify("start", "custom") == "salt/custom/start"
