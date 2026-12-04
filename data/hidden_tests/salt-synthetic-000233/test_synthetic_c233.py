"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.puppet import _format_fact


def test_regression_value_containing_arrow():
    assert _format_fact("motd => Welcome => admin") == ("motd", "Welcome => admin")


def test_preservation_simple_and_invalid():
    assert _format_fact("kernel => Linux\n") == ("kernel", "Linux")
    assert _format_fact("garbage") == (None, None)
