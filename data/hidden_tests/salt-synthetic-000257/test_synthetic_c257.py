"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.virtualenv_mod import _is_python_binary


def test_regression_minor_version_binary():
    result = _is_python_binary("/usr/bin/python3.11")
    assert result is True


def test_preservation_other_names():
    assert _is_python_binary("python3") is True
    assert _is_python_binary("PyPy3") is True
    assert _is_python_binary("python.exe") is True
    assert _is_python_binary("/usr/bin/virtualenv") is False
