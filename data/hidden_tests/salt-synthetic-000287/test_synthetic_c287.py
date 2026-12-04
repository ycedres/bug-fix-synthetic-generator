"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.thin import _is_shareable


def test_regression_module_path():
    result = _is_shareable("/usr/lib/python3/site-packages/jinja2")
    assert result is True


def test_preservation_names():
    assert _is_shareable("msgpack") is True
    assert _is_shareable("/usr/lib/python3/site-packages/yaml") is False
