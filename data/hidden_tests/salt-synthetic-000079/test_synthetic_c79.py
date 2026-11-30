"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.url import strip_proto


def test_regression_http_prefix():
    assert strip_proto("http://example.com/x") == "example.com/x"


def test_preservation_no_protocol():
    assert strip_proto("no-proto") == "no-proto"
    assert strip_proto("/path") == "/path"
