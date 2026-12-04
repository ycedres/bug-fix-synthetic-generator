"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.output.txt import output


def test_regression_string_ends_with_newline():
    assert output("hello") == "hello\n"


def test_preservation_dicts_and_other_data():
    assert output({"m": "a\nb"}) == "m: a\nm: b\n"
    assert output({"m": 5}) == "m: 5\n"
    assert output([1, 2]) == "[1, 2]\n"
