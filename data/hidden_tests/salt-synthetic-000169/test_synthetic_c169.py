"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.timeout import wait_for


def test_regression_returns_truthy_result():
    assert wait_for(lambda: "ready", timeout=1) == "ready"


def test_preservation_default_on_timeout():
    assert wait_for(lambda: 0, timeout=0.2, step=0.05, default="gave up") == "gave up"
    assert wait_for(lambda x: x, timeout=0.2, step=0.05, func_args=(0,)) is None
