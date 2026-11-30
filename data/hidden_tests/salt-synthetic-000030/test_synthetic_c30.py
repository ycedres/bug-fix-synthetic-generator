"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.saltclass import dict_merge


def test_regression_absent_key_strips_marker():
    merged = dict_merge({}, {"a": ["^", 1]})
    assert len(merged["a"]) == 1
    assert merged["a"][0] == 1


def test_preservation_absent_plain_and_present_lists():
    assert dict_merge({}, {"a": [1]}) == {"a": [1]}
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
