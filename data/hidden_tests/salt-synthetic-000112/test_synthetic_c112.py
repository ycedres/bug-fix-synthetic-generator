"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.beacons import list_to_dict


def test_regression_first_entry_included():
    assert list_to_dict([{"interval": 10}, {"disable": False}]) == {"interval": 10, "disable": False}


def test_preservation_empty_and_override():
    assert list_to_dict([]) == {}
    assert list_to_dict([{"a": 1}, {"a": 2}]) == {"a": 2}
