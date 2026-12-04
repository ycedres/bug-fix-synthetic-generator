"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import re

from salt.states.mount import _size_convert

SIZE = re.compile(r"(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)")


def test_regression_megabytes():
    assert _size_convert(SIZE.match("2m")) == 2048


def test_preservation_kilobytes_and_gigabytes():
    assert _size_convert(SIZE.match("512k")) == 512
    assert _size_convert(SIZE.match("1g")) == 1048576
