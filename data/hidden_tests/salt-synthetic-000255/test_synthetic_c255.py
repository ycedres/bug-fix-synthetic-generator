"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.aws_sqs import _parse_queue_list


def test_regression_endpoint_with_path():
    url = "http://sqs.local/proxy/000000000000/orders"
    assert list(_parse_queue_list({"stdout": [url]})) == ["orders"]


def test_preservation_standard_urls():
    urls = [
        "https://sqs.eu-west-1.amazonaws.com/123456789012/orders",
        "https://sqs.eu-west-1.amazonaws.com/123456789012/billing",
    ]
    assert _parse_queue_list({"stdout": urls}) == {"orders": urls[0], "billing": urls[1]}
