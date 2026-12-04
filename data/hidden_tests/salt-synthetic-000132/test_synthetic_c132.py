"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.kickstart import parse_clearpart


def test_regression_initlabel_spelling():
    assert parse_clearpart("clearpart --all --initlabel") == {"all": True, "init_label": True}


def test_preservation_other_options():
    assert parse_clearpart("clearpart --all --drives=sda") == {"all": True, "drives": "sda"}
    assert parse_clearpart("clearpart --init_label") == {"init_label": True}
