"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.pkgin import _splitpkg


def test_regression_hyphenated_package_name():
    assert _splitpkg("py39-requests-2.31nb1") == ["py39-requests", "2.31nb1"]


def test_preservation_simple_and_non_package():
    assert _splitpkg("foobar-1.0nb1") == ["foobar", "1.0nb1"]
    assert _splitpkg("vim-9.0;y") == ["vim", "9.0"]
    assert _splitpkg("No") is None
    assert _splitpkg("<") is None
