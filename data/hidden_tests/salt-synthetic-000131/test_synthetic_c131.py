"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.kickstart import clean_args


def test_regression_unset_flags_removed():
    args = {"name": "web", "gid": "10", "system": False, "home": None}
    assert clean_args(args) == {"name": "web", "gid": "10"}


def test_preservation_set_values_kept():
    assert clean_args({"name": "web", "system": True}) == {"name": "web", "system": True}
    assert clean_args({"home": None}) == {}
