"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.msgpack import packb, unpackb


def test_regression_encoding_is_sanitized():
    assert unpackb(packb("x"), raw=False, encoding="utf-8") == "x"


def test_preservation_default_roundtrip():
    assert unpackb(packb("x"), raw=False) == "x"
    assert unpackb(packb({"a": 1}), raw=False) == {"a": 1}
