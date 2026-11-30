"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import io

from salt.utils.msgpack import packb, unpack


def test_regression_encoding_is_sanitized():
    assert unpack(io.BytesIO(packb("x")), raw=False, encoding="utf-8") == "x"


def test_preservation_default_unpack():
    assert unpack(io.BytesIO(packb("x")), raw=False) == "x"
