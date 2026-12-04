"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.beacons import remove_hidden_options


def test_regression_whitelisted_hidden_option_kept():
    config = [{"_hidden": 1}, {"_allowed": 2}, {"interval": 5}]
    assert remove_hidden_options(config, ["_allowed"]) == [{"_allowed": 2}, {"interval": 5}]


def test_preservation_public_options_untouched():
    config = [{"interval": 5}, {"disable": False}]
    assert remove_hidden_options(config, ["_allowed"]) == [{"interval": 5}, {"disable": False}]
    assert remove_hidden_options([], []) == []
