"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from collections import OrderedDict

import pytest

from salt.utils.dns import _data2rec


def test_regression_last_field_keeps_spaces():
    schema = OrderedDict([("keytag", int), ("digest", str)])
    assert _data2rec(schema, "2371 AB CD") == {"keytag": 2371, "digest": "ABCD"}


def test_preservation_exact_and_single_fields():
    schema = OrderedDict([("prio", int), ("weight", int), ("name", str)])
    assert _data2rec(schema, "10 20 mail.example.com") == {
        "prio": 10, "weight": 20, "name": "mail.example.com",
    }
    assert _data2rec(OrderedDict([("name", str)]), "example.com") == "example.com"
    with pytest.raises(ValueError):
        _data2rec(schema, "10 20")
