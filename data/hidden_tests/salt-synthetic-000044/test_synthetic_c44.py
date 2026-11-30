"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import multiprocessing
from unittest.mock import patch

from salt.utils.platform import spawning_platform


def test_regression_forkserver_is_spawning():
    with patch.object(multiprocessing, "get_start_method", return_value="forkserver"):
        assert spawning_platform() is True


def test_preservation_spawn_and_fork():
    with patch.object(multiprocessing, "get_start_method", return_value="spawn"):
        assert spawning_platform() is True
    with patch.object(multiprocessing, "get_start_method", return_value="fork"):
        assert spawning_platform() is False
