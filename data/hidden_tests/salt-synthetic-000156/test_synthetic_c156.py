"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.serializers.configparser import serialize


def test_regression_non_string_values():
    assert serialize({"main": {"port": 8080, "debug": True}}) == "[main]\nport = 8080\ndebug = True\n\n"


def test_preservation_string_values():
    assert serialize({"main": {"name": "web"}}) == "[main]\nname = web\n\n"
