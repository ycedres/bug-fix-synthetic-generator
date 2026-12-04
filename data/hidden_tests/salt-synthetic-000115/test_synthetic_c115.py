"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.mine import parse_function_definition


def test_regression_list_form_kwargs_exclude_function_name():
    definition = ["eth0", {"mine_function": "network.ip_addrs"}, {"cidr": "10.0.0.0/8"}]
    name, args, kwargs, acl = parse_function_definition(definition)
    assert kwargs == {"cidr": "10.0.0.0/8"}


def test_preservation_dict_form():
    out = parse_function_definition({"mine_function": "grains.get", "key": "os"})
    assert out == ("grains.get", [], {"key": "os"}, {})


def test_preservation_list_form_name_args_and_acl():
    definition = ["eth0", {"mine_function": "network.ip_addrs"}, {"allow_tgt": "web*"}]
    name, args, kwargs, acl = parse_function_definition(definition)
    assert name == "network.ip_addrs"
    assert args == ["eth0"]
    assert acl == {"allow_tgt": "web*"}
