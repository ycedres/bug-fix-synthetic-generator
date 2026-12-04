"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.debconfmod import _unpack_lines


def test_regression_comment_lines_skipped():
    out = "# Do you agree?\ntzdata\ttzdata/Areas\tselect\tEurope\n"
    assert _unpack_lines(out) == [("tzdata", "tzdata/Areas", "select", "Europe")]


def test_preservation_selection_lines():
    out = "tzdata\ttzdata/Areas\tselect\tEurope\nlocales locales/default select en_US.UTF-8\n"
    assert _unpack_lines(out) == [
        ("tzdata", "tzdata/Areas", "select", "Europe"),
        ("locales", "locales/default", "select", "en_US.UTF-8"),
    ]
