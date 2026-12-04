"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.opkg import _parse_reported_packages_from_remove_output


def test_regression_package_names_reported():
    out = "Removing vim (9.0) from root...\nRemoving nano (7.2) from root...\n"
    assert _parse_reported_packages_from_remove_output(out) == {"vim": "", "nano": ""}


def test_preservation_unrelated_output():
    assert _parse_reported_packages_from_remove_output("Nothing to remove.\n") == {}
    assert _parse_reported_packages_from_remove_output("") == {}
