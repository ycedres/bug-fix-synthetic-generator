"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import io

import msgpack

from salt.utils.msgpack import pack


def test_regression_encoding_is_sanitized():
    buf = io.BytesIO()
    pack(1, buf, encoding="utf-8")
    buf.seek(0)
    assert msgpack.unpack(buf, raw=False) == 1


def test_preservation_default_pack():
    buf = io.BytesIO()
    pack("x", buf)
    buf.seek(0)
    assert msgpack.unpack(buf, raw=False) == "x"
