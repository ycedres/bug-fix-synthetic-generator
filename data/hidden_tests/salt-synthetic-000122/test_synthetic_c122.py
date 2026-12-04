"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.dns import _tree


def test_regression_domain_itself_listed_first():
    assert _tree("dc2.ams2.example.com", "com") == [
        "dc2.ams2.example.com",
        "ams2.example.com",
        "example.com",
    ]


def test_preservation_parents_and_errors():
    assert _tree("a.example.com.", "com")[-1] == "example.com"
    assert "ams2.example.com" in _tree("dc2.ams2.example.com", "com")
    with pytest.raises(AssertionError):
        _tree("localhost", "com")
