"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.grains.core import _derive_os_grain


def test_regression_long_name_mapped():
    assert _derive_os_grain("Red Hat Enterprise Linux") == "RedHat"


def test_preservation_unmapped_names():
    assert _derive_os_grain("Gentoo") == "Gentoo"
    assert _derive_os_grain("My Distro Linux") == "My Distro"
