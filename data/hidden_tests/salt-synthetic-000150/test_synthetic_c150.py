"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import copy

from salt.utils.datastructures import DefaultOrderedDict


def test_regression_deepcopy_is_independent():
    d = DefaultOrderedDict(list, [("a", [1])])
    c = copy.deepcopy(d)
    c["a"].append(2)
    assert d["a"] == [1]


def test_preservation_copy_keeps_factory_and_items():
    d = DefaultOrderedDict(list, [("a", [1]), ("b", [2])])
    c = copy.deepcopy(d)
    assert list(c.items()) == [("a", [1]), ("b", [2])]
    assert c.default_factory is list
    assert c["new"] == []
