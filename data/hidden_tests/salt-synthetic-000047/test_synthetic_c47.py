"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.json import find_json


def test_regression_array_is_found():
    assert find_json("noise [1, 2] tail") == [1, 2]


def test_preservation_object_and_errors():
    assert find_json('noise {"a": 1} tail') == {"a": 1}
    with pytest.raises(ValueError):
        find_json("no json here")
    with pytest.raises(ValueError):
        find_json("{bad}")
