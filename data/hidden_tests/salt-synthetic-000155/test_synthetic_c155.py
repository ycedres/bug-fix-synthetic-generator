"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.output.newline_values_only import _get_values, output


def test_regression_list_values_flattened():
    data = {"m1": ["127.0.0.1", "10.0.0.1"], "m2": 8}
    assert _get_values(data) == ["127.0.0.1", "10.0.0.1", 8]


def test_preservation_scalar_values():
    assert output({"m1": 8, "m2": 10}) == "8\n10"
    assert _get_values({}) == []
