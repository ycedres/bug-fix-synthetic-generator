"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.sanitizers import mask_args_value


def test_regression_only_matching_line_masked():
    data = "host: 10.0.0.1\nuser: root"
    assert mask_args_value(data, "host*") == "host: ** hidden **\nuser: root"


def test_preservation_no_mask():
    data = "host: 10.0.0.1\nuser: root"
    assert mask_args_value(data, None) == data
    assert mask_args_value(data, "") == data
