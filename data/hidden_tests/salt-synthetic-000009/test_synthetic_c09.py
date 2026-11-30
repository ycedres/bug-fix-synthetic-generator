"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.dictupdate import merge, merge_list


def test_regression_shared_keys_keep_source_order():
    assert merge_list({"a": 1}, {"a": 3}) == {"a": [1, 3]}
    assert merge({"pkg": "vim"}, {"pkg": "git"}, strategy="list") == {"pkg": ["vim", "git"]}


def test_preservation_unshared_keys():
    assert merge_list({"b": 2}, {"c": 4}) == {"b": 2}
    assert merge_list({}, {"x": 1}) == {}
    assert merge_list({"a": [1]}, {}) == {"a": [1]}
