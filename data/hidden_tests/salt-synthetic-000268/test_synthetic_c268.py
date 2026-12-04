"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.netsnmp import _expand_config


def test_regression_defaults_not_modified():
    defaults = {"location": "dc1"}
    _expand_config({"contact": "ops"}, defaults)
    assert defaults == {"location": "dc1"}


def test_preservation_merge_result():
    assert _expand_config({"contact": "ops"}, {"location": "dc1"}) == {"location": "dc1", "contact": "ops"}
    assert _expand_config(None, None) == {}
    assert _expand_config({"contact": "ops"}, None) == {"contact": "ops"}
