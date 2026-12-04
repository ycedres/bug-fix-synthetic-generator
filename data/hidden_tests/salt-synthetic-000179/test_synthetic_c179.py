"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.grub_legacy import _parse_line


def test_regression_key_is_first_word():
    assert _parse_line("kernel /vmlinuz ro quiet") == ("kernel", "/vmlinuz ro quiet")


def test_preservation_single_word():
    assert _parse_line("hiddenmenu") == ("hiddenmenu", "")
