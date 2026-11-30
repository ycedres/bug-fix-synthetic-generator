"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import msgpack

from salt.utils.msgpack import packb


def test_regression_integer_roundtrip():
    assert msgpack.unpackb(packb(1)) == 1


def test_preservation_string_roundtrip():
    assert msgpack.unpackb(packb("x")) == "x"
    assert msgpack.unpackb(packb("1")) == "1"
