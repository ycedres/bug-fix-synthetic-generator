"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.grains.core import _os_release_quirks_for_osrelease


def test_regression_pretty_name_without_codename():
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel GNU/Linux 5"}) == "5"


def test_preservation_codename_and_other_distros():
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel GNU/Linux 5 (Eagle)"}) == "5"
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel"}) is None
    assert _os_release_quirks_for_osrelease({"ID": "debian", "PRETTY_NAME": "Debian GNU/Linux 12"}) is None
