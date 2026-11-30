"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import os

from salt.utils.state import job_queue_dir, queue_base_dir


def test_regression_job_queue_dirname():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(job_queue_dir(opts)) == "job_queue"


def test_preservation_parent():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(job_queue_dir(opts)) == queue_base_dir(opts)
