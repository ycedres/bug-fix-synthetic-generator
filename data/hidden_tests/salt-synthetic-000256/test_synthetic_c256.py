"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.parted_partition import _validate_partition_boundary


def test_regression_fractional_boundary():
    assert _validate_partition_boundary("1.5GB") is None


def test_preservation_integer_and_invalid():
    assert _validate_partition_boundary("100MB") is None
    assert _validate_partition_boundary(2048) is None
    with pytest.raises(CommandExecutionError):
        _validate_partition_boundary("10parsecs")
