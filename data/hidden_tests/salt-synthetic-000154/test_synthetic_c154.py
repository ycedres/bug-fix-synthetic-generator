"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.serializers import SerializationError
from salt.serializers.keyvalue import serialize


def test_regression_tuple_of_pairs():
    assert serialize((("A", "1"), ("B", "2")), line_ending="\n") == "A=1\nB=2"


def test_preservation_lists_dicts_and_scalars():
    assert serialize([("A", "1")]) == "A=1"
    assert serialize({"A": "1"}) == "A=1"
    with pytest.raises(SerializationError):
        serialize("A=1")
