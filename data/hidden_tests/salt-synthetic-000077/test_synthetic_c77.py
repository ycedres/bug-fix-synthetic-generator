"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import json

from salt.utils.json import loads


def test_regression_default_module():
    assert loads('{"a": 1}') == {"a": 1}


def test_preservation_explicit_module():
    assert loads('{"a": 1}', _json_module=json) == {"a": 1}
