"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.kmod import _strip_module_name


def test_regression_options_stripped():
    assert _strip_module_name("bonding mode=4 miimon=1000") == "bonding"


def test_preservation_bare_and_blank():
    assert _strip_module_name("loop") == "loop"
    assert _strip_module_name("  ") is False
