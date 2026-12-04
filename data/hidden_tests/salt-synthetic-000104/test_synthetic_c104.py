"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.locales import join_locale


def _comps(**kw):
    base = {"language": "", "territory": "", "codeset": "", "modifier": "", "charmap": ""}
    base.update(kw)
    return base


def test_regression_codeset_is_joined():
    assert join_locale(_comps(language="en", territory="US", codeset="UTF-8")) == "en_US.UTF-8"
    assert join_locale(_comps(language="de", codeset="ISO-8859-1")) == "de.ISO-8859-1"


def test_preservation_language_territory_modifier_charmap():
    assert join_locale(_comps(language="en")) == "en"
    assert join_locale(_comps(language="en", territory="GB")) == "en_GB"
    got = join_locale(_comps(language="ca", territory="ES", modifier="valencia", charmap="UTF-8"))
    assert got == "ca_ES@valencia UTF-8"
