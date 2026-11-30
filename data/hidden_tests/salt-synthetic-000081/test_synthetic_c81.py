"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.compat import cmp


def test_regression_mixed_types_raise():
    with pytest.raises(TypeError):
        cmp({}, 1)


def test_preservation_dicts_and_scalars():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp(1, 2) == -1
