"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.dvs import _get_changes_from_diff_dict


def test_regression_list_old_value():
    diff = {"vlans": {"val1": ["10", "20"], "val2": ["30"]}}
    assert _get_changes_from_diff_dict(diff) == ["vlans from '10, 20' to '30'"]


def test_preservation_strings_and_nesting():
    diff = {"uplink": {"mtu": {"val1": 1500, "val2": 9000}, "name": {"val1": "a", "val2": "b"}}}
    assert _get_changes_from_diff_dict(diff) == ["uplink:", "\tmtu from 1500 to 9000", "\tname from 'a' to 'b'"]
