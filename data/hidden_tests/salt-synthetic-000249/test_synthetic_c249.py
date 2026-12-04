"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.sanitizers import mask_args_value


def test_regression_value_with_colon():
    assert mask_args_value("host: 10.0.0.1:2222", "host*") == "host: ** hidden **"


def test_preservation_simple_and_no_mask():
    assert mask_args_value("user: root", "user*") == "user: ** hidden **"
    assert mask_args_value("host: 10.0.0.1:2222", None) == "host: 10.0.0.1:2222"
