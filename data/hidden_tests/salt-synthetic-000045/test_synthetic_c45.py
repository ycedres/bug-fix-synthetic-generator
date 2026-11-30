"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import os

from salt.utils.state import queue_base_dir


def test_regression_queues_directory():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    parent = os.path.dirname(queue_base_dir(opts))
    assert os.path.basename(parent) == "queues"


def test_preservation_cachedir_and_master():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    base = queue_base_dir(opts)
    assert base.startswith(opts["cachedir"])
    assert base.endswith("master-a")
