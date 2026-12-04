"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from collections import OrderedDict

from salt.serializers.python import serialize


def test_regression_width_option_applied():
    assert "\n" in serialize({"k": list(range(10))}, width=20)


def test_preservation_plain_and_ordered_data():
    assert serialize({"a": 1}) == "{'a': 1}"
    assert serialize(OrderedDict([("b", 2), ("a", 1)])) == "{'a': 1, 'b': 2}"
