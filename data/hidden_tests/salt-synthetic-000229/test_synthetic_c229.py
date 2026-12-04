"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from decimal import Decimal

from salt.grains.junos import _remove_complex_types


def test_regression_nested_decimals_converted():
    assert _remove_complex_types({"re0": {"temp": Decimal("41.5")}}) == {"re0": {"temp": "41.5"}}


def test_preservation_top_level_and_plain_values():
    assert _remove_complex_types({"uptime": Decimal("10")}) == {"uptime": "10"}
    assert _remove_complex_types({"model": "mx480", "re": {}}) == {"model": "mx480", "re": {}}
