"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import os

from salt.utils.state import queue_base_dir


def test_regression_master_id_sanitized():
    opts = {"cachedir": "/tmp/cache", "master": "127.0.0.1:4506"}
    assert os.path.basename(queue_base_dir(opts)) == "127.0.0.1_4506"


def test_preservation_simple_master():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert queue_base_dir(opts) == "/tmp/cache/queues/master-a"
