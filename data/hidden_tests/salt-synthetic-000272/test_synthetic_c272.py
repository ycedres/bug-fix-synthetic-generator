"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import re

from salt.states.mount import _size_convert

SIZE = re.compile(r"(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)")


def test_regression_gigabytes():
    assert _size_convert(SIZE.match("2g")) == 2097152


def test_preservation_k_and_m():
    assert _size_convert(SIZE.match("512k")) == 512
    assert _size_convert(SIZE.match("2m")) == 2048
