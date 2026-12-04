"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import sys

import pytest

from salt.serializers.keyvalue import serialize

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="checks the non-Windows default")


def test_regression_default_line_ending_on_linux():
    assert serialize({"A": "1", "B": "2"}) == "A=1\nB=2"


def test_preservation_explicit_line_ending():
    assert serialize({"A": "1", "B": "2"}, line_ending="\r\n") == "A=1\r\nB=2"
    assert serialize({"A": "1"}) == "A=1"
