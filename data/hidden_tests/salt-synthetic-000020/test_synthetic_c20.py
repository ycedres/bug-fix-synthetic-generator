"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.listdiffer import list_diff


def test_regression_added_and_removed_direction():
    d = list_diff([{"key": 1}], [{"key": 2}], "key")
    assert d.added[0]["key"] == 2
    assert d.removed[0]["key"] == 1


def test_preservation_matching_items():
    d = list_diff([{"key": 1}, {"key": 2}], [{"key": 1}, {"key": 2}], "key")
    assert d.added == []
    assert d.removed == []
