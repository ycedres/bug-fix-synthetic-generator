"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.states.heat import _parse_template


def test_regression_empty_template():
    with pytest.raises(ValueError, match="Template format version not found"):
        _parse_template("  \n")


def test_preservation_valid_template():
    tpl = _parse_template("heat_template_version: 2018-08-31\nresources: {}\n")
    assert tpl["resources"] == {}
