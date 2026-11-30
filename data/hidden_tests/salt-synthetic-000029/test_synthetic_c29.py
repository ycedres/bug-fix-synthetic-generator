"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.saltclass import dict_merge


def test_regression_override_marker_replaces_list():
    merged = dict_merge({"a": [1]}, {"a": ["^", 2]})
    assert len(merged["a"]) == 1
    assert merged["a"][0] == 2


def test_preservation_plain_lists_and_scalars():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": [1]}) == {"a": [1]}
