"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.states.test import _if_str_then_list


def test_regression_string_wrapped():
    assert _if_str_then_list("pkg.installed") == ["pkg.installed"]


def test_preservation_lists_and_invalid():
    assert _if_str_then_list(["a", "b"]) == ["a", "b"]
    with pytest.raises(TypeError):
        _if_str_then_list(5)
