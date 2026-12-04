"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.aggregation import levelise


def test_regression_integer_level_decrements():
    assert levelise(2) == (True, 1)


def test_preservation_bool_and_sequence_levels():
    assert levelise(True) == (True, True)
    assert levelise(False) == (False, False)
    assert levelise(0) == (False, False)
    assert levelise("10") == (True, "0")
    assert levelise([1, 0]) == (True, [0])
