"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import SaltRenderError
from salt.renderers.stateconf import _relative_to_abs_sls


def test_regression_relative_from_top_level_sls():
    assert _relative_to_abs_sls(".users", "top") == "users"


def test_preservation_nested_and_too_deep():
    assert _relative_to_abs_sls(".foo", "a.b.c") == "a.b.foo"
    assert _relative_to_abs_sls("..x", "a.b.c") == "a.x"
    with pytest.raises(SaltRenderError):
        _relative_to_abs_sls("....x", "a.b")
