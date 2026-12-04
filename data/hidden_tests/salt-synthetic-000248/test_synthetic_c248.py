"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.event import tagify


def test_regression_list_suffix_joined():
    assert tagify(["20240315103000123456", "ret"], "job") == "salt/job/20240315103000123456/ret"


def test_preservation_string_suffix():
    assert tagify("abc") == "salt/abc"
    assert tagify("start", "custom") == "salt/custom/start"
