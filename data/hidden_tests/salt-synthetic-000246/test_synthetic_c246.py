"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.locales import join_locale


def test_regression_modifier_separator():
    assert join_locale({"language": "ca", "territory": "ES", "modifier": "valencia"}) == "ca_ES@valencia"


def test_preservation_without_modifier():
    assert join_locale({"language": "de", "territory": "DE", "codeset": "UTF-8"}) == "de_DE.UTF-8"
    assert join_locale({"language": "C"}) == "C"
