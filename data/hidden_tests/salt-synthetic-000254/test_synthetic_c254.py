"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.github import _format_pr

PR = {
    "id": 900100,
    "number": 42,
    "state": "open",
    "title": "Fix typo",
    "user": {"login": "octo"},
    "html_url": "https://example.invalid/pull/42",
    "base": {"ref": "main"},
}


def test_regression_pr_number():
    assert _format_pr(dict(PR))["pr_number"] == 42


def test_preservation_other_fields():
    ret = _format_pr(dict(PR))
    assert ret["id"] == 900100
    assert ret["user"] == "octo"
    assert ret["base_branch"] == "main"
    assert ret["title"] == "Fix typo"
