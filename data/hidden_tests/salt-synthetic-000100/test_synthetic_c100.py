"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.utils.msgpack import packb, unpackb


def test_regression_packb_uses_pack_options():
    assert unpackb(packb("x"), raw=False) == "x"


def test_preservation_unsupported_type_raises():
    with pytest.raises(TypeError):
        packb(object())
