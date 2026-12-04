"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.opkg import _convert_to_standard_attr


def test_regression_unmapped_attr_lowercased():
    assert _convert_to_standard_attr("Version") == "version"


def test_preservation_mapped_attrs():
    assert _convert_to_standard_attr("Maintainer") == "packager"
    assert _convert_to_standard_attr("Package") == "name"
    assert _convert_to_standard_attr("status") == "status"
