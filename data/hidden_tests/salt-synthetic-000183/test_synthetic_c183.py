"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.btrfs import _parse_proplist


def test_regression_descriptions_with_spaces():
    data = "ro              Set/get read-only flag\nlabel           Set/get label"
    assert _parse_proplist(data) == {"ro": "Set/get read-only flag", "label": "Set/get label"}


def test_preservation_single_word_values():
    assert _parse_proplist("ro true\ncompression zstd") == {"ro": "true", "compression": "zstd"}
    assert _parse_proplist("") == {}
