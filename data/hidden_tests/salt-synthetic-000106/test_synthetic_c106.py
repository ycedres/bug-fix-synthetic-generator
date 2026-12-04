"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.locales import split_locale


def test_regression_language_comes_before_territory():
    comps = split_locale("ca_ES.UTF-8@valencia")
    assert comps["language"] == "ca"
    assert comps["territory"] == "ES"


def test_preservation_codeset_modifier_charmap():
    comps = split_locale("ca_ES.UTF-8@valencia UTF-8")
    assert comps["codeset"] == "UTF-8"
    assert comps["modifier"] == "valencia"
    assert comps["charmap"] == "UTF-8"
    assert split_locale("de_DE")["codeset"] == ""
