"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.gzip_util import compress, uncompress


def test_regression_level_changes_output():
    level9 = compress(b"a" * 10000, compresslevel=9)
    level1 = compress(b"a" * 10000, compresslevel=1)
    assert (len(level9) != len(level1)) is True


def test_preservation_roundtrip():
    assert uncompress(compress(b"hello")) == b"hello"
    assert uncompress(compress(b"")) == b""
