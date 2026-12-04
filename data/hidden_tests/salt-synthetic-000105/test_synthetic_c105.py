"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.locales import normalize_locale


def test_regression_codeset_hyphen_removed():
    assert normalize_locale("en_us.UTF-8") == "en_US.utf8"
    assert normalize_locale("de_DE.ISO-8859-1") == "de_DE.iso88591"


def test_preservation_territory_and_charmap():
    assert normalize_locale("de_de") == "de_DE"
    assert normalize_locale("en_us.UTF8 UTF-8") == "en_US.utf8"
    assert normalize_locale("fr") == "fr"
