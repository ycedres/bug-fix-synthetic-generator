"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import os

from salt.utils.state import queue_base_dir, state_queue_dir


def test_regression_state_queue_dirname():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(state_queue_dir(opts)) == "state_queue"


def test_preservation_parent():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(state_queue_dir(opts)) == queue_base_dir(opts)
