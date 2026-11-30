"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.gzip_util import compress, uncompress


def test_regression_full_payload():
    assert uncompress(compress(b"hello")) == b"hello"


def test_preservation_empty_payload():
    assert uncompress(compress(b"")) == b""
