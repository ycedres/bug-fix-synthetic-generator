"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.netbox import _strip_url_field


def test_regression_nested_urls_removed():
    data = {
        "url": "https://nb/api/dcim/devices/7/",
        "name": "sw1",
        "site": {"url": "https://nb/api/dcim/sites/1/", "name": "mad1"},
    }
    assert _strip_url_field(data) == {"name": "sw1", "site": {"name": "mad1"}}


def test_preservation_top_level_url():
    assert _strip_url_field({"url": "u", "name": "sw1"}) == {"name": "sw1"}
    assert _strip_url_field({"name": "sw1"}) == {"name": "sw1"}
