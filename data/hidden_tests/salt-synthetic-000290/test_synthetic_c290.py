"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.states.heat import _parse_template


def test_regression_hot_template():
    tpl = _parse_template("heat_template_version: 2018-08-31\nresources: {}\n")
    assert "resources" in tpl


def test_preservation_other_formats():
    assert _parse_template('{"AWSTemplateFormatVersion": "2010-09-09"}') == {"AWSTemplateFormatVersion": "2010-09-09"}
    with pytest.raises(ValueError):
        _parse_template("resources: {}\n")
