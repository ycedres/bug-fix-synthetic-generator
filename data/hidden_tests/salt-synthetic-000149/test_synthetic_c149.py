"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.datastructures import DefaultOrderedDict


def test_regression_default_value_is_stored():
    d = DefaultOrderedDict(list)
    d["a"].append(1)
    assert d["a"] == [1]


def test_preservation_existing_keys_and_no_factory():
    d = DefaultOrderedDict(list, [("x", [9])])
    assert d["x"] == [9]
    assert d["y"] == []
    with pytest.raises(KeyError):
        DefaultOrderedDict()["missing"]
