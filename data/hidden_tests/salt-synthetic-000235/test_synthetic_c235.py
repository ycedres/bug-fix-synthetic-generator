"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.pip import _format_env_vars


def test_regression_values_stringified():
    assert _format_env_vars({"PIP_TIMEOUT": 60}) == {"PIP_TIMEOUT": "60"}


def test_preservation_strings_none_and_invalid():
    assert _format_env_vars({"PIP_INDEX_URL": "https://mirror/simple"}) == {"PIP_INDEX_URL": "https://mirror/simple"}
    assert _format_env_vars(None) == {}
    with pytest.raises(CommandExecutionError):
        _format_env_vars(["PIP_TIMEOUT=60"])
