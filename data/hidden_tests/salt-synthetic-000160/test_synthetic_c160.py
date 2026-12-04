"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.environment import get_module_environment


def _env(config):
    return {
        "__opts__": {"system-environment": {"modules": config}},
        "__file__": "/srv/salt/modules/aptpkg.py",
        "__virtualname__": "pkg",
    }


def test_regression_physical_module_name():
    env = _env({"aptpkg": {"_": {"LC_ALL": "C"}}})
    assert get_module_environment(env) == {"LC_ALL": "C"}


def test_preservation_virtual_name_and_function():
    env = _env({"pkg": {"_": {"A": "1"}, "install": {"B": "2"}}})
    assert get_module_environment(env) == {"A": "1"}
    assert get_module_environment(env, "install") == {"A": "1", "B": "2"}
    assert get_module_environment(None) == {}
