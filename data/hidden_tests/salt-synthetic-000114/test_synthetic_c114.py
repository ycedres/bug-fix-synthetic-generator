"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.doc import parse_docstring


def test_regression_one_liner_dependencies():
    doc = "Manage things.\n\nRequired python modules: boto3, requests\n"
    assert parse_docstring(doc)["deps"] == ["boto3", "requests"]


def test_preservation_depends_block_and_none():
    assert parse_docstring(":depends: - boto3\n")["deps"] == ["boto3"]
    assert parse_docstring("Required python modules: boto3\n")["deps"] == ["boto3"]
    assert parse_docstring("Nothing here.\n") == {"full": "Nothing here.\n", "deps": []}
