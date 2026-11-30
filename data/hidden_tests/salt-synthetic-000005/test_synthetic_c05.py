"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import salt.utils.data


def test_regression_exact_count_is_accepted():
    assert salt.utils.data.exactly_one([True]) is True
    assert salt.utils.data.exactly_n([1, 1], 2) is True
    assert salt.utils.data.exactly_n([0, "x", None, 3], 2) is True
    assert salt.utils.data.exactly_n([0], 1) is False
    assert salt.utils.data.exactly_n([1], 2) is False


def test_preservation_too_many_truthy_items_rejected():
    assert salt.utils.data.exactly_one([1, 1]) is False
    assert salt.utils.data.exactly_one([True, True, False]) is False
    assert salt.utils.data.exactly_n([1, 1, 1], 2) is False
    assert salt.utils.data.exactly_n([1, 1, 1, 1], 2) is False
