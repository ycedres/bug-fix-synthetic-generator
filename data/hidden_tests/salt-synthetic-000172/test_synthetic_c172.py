"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.disk import _clean_flags


def test_regression_several_flags_kept():
    assert _clean_flags("hT", "disk.usage") == "hT"


def test_preservation_none_single_and_invalid():
    assert _clean_flags(None, "disk.usage") == ""
    assert _clean_flags("i", "disk.inodeusage") == "i"
    with pytest.raises(CommandExecutionError):
        _clean_flags("hz", "disk.usage")
