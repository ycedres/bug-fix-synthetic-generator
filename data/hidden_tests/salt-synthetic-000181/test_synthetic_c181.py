"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.udev import _normalize_info


def test_regression_single_values_unwrapped():
    assert _normalize_info({"N": ["sda"]}) == {"N": "sda"}


def test_preservation_empty_lists_and_dicts():
    assert _normalize_info({}) == {}
    assert _normalize_info({"E": []}) == {"E": []}
