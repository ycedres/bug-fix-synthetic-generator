"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import os

from salt.utils.state import queue_base_dir, queue_lock_path


def test_regression_lock_filename():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(queue_lock_path(opts)) == "queue.lock"


def test_preservation_lock_directory():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(queue_lock_path(opts)) == queue_base_dir(opts)
