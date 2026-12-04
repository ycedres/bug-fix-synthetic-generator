"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.parallels import _normalize_args


def test_regression_sequence_items_stringified():
    assert _normalize_args(("--memsize", 1024)) == ["--memsize", "1024"]


def test_preservation_strings_and_scalars():
    assert _normalize_args("--name 'my vm'") == ["--name", "my vm"]
    assert _normalize_args(5) == ["5"]
    assert _normalize_args(["a"]) == ["a"]
