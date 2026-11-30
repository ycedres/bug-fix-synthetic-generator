"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.gzip_util import compress, uncompress


def test_regression_case_preserved():
    assert uncompress(compress(b"abc")) == b"abc"


def test_preservation_non_letters_and_empty():
    assert uncompress(compress(b"123")) == b"123"
    assert uncompress(compress(b"")) == b""
