"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.yamldumper import OrderedDumper, get_dumper


def test_regression_safe_dumper():
    assert get_dumper("SafeOrderedDumper").__name__ == "SafeOrderedDumper"


def test_preservation_known_and_unknown():
    assert get_dumper("OrderedDumper") is OrderedDumper
    assert get_dumper("not-a-dumper") is None
