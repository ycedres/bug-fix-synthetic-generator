"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.yumpkg import _strip_headers


def test_regression_capitalised_header_removed():
    assert _strip_headers("Installed Packages\nvim.x86_64 9.0") == "vim.x86_64 9.0\n"


def test_preservation_lowercase_and_custom_headers():
    assert _strip_headers("installed packages\nvim.x86_64 9.0") == "vim.x86_64 9.0\n"
    assert _strip_headers("extras\nvim 9.0", "Extras") == "vim 9.0\n"
