"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.doc import strip_rst


def test_regression_directives_replaced():
    assert strip_rst({"f": ".. note:: Be careful."})["f"] == "Note: Be careful."
    assert strip_rst({"g": ".. versionadded:: 3006"})["g"] == "New in version 3006"


def test_preservation_empty_and_plain_docstrings():
    assert strip_rst({"f": None}) == {"f": None}
    assert strip_rst({"f": ""}) == {"f": ""}
    assert strip_rst({"f": "Plain text."}) == {"f": "Plain text."}
