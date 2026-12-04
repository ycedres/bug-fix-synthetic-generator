"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.nagios import _format_dict_key


def test_regression_spaces_removed_from_key():
    assert _format_dict_key("-w 5 -c 10", "check_load") == "check_load_-w5-c10"


def test_preservation_no_args():
    assert _format_dict_key("", "check_load") == "check_load"
    assert _format_dict_key("-v", "check_ssh") == "check_ssh_-v"
