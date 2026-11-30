"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.stringutils import camel_to_snake_case


def test_regression_trailing_uppercase_run():
    assert camel_to_snake_case("getHTTP") == "get_http"
    assert camel_to_snake_case("ABC") == "abc"


def test_preservation_common_camel_case():
    assert camel_to_snake_case("fooBar") == "foo_bar"
    assert camel_to_snake_case("FooBar") == "foo_bar"
    assert camel_to_snake_case("simpleX") == "simple_x"
    assert camel_to_snake_case("a") == "a"


def test_preservation_acronym_followed_by_word():
    assert camel_to_snake_case("getHTTPResponse") == "get_http_response"
