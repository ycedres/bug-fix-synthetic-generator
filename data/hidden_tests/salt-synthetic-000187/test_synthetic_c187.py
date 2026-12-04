"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.highstate_doc import _format_markdown_link


def test_regression_spaces_become_hyphens():
    assert _format_markdown_link("Install nginx (web)") == "Install-nginx-web"


def test_preservation_symbols_removed():
    assert _format_markdown_link("nginx") == "nginx"
    assert _format_markdown_link("pkg.installed:vim") == "pkginstalledvim"
