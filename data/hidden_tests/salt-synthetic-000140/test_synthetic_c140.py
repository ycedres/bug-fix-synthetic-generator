"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.yamlencoding import yaml_encode


def test_regression_strings_are_quoted():
    assert yaml_encode("yes") == '"yes"'


def test_preservation_numbers_bools_and_errors():
    assert yaml_encode(5) == "5"
    assert yaml_encode(True) == "true"
    with pytest.raises(TypeError):
        yaml_encode([1, 2])
