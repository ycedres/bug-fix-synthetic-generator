"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.oset import OrderedSet


def test_regression_pop_returns_last():
    assert OrderedSet(["a", "b", "c"]).pop() == "c"


def test_preservation_empty_and_single():
    with pytest.raises(KeyError):
        OrderedSet().pop()
    s = OrderedSet(["x"])
    assert s.pop() == "x"
    assert len(s) == 0
