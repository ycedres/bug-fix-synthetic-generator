"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.locales import split_locale


def test_regression_codeset():
    assert split_locale("de_DE.UTF-8")["codeset"] == "UTF-8"


def test_preservation_no_codeset():
    assert split_locale("en_US") == {
        "charmap": "", "modifier": "", "codeset": "", "language": "en", "territory": "US",
    }
    assert split_locale("C")["language"] == "C"
