"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import salt.output.pprint_out as pprint_out


def test_regression_exception_message(monkeypatch):
    monkeypatch.setattr(pprint_out, "__opts__", {}, raising=False)
    assert pprint_out.output(ValueError("boom")) == "'boom'"


def test_preservation_data_and_indent(monkeypatch):
    monkeypatch.setattr(pprint_out, "__opts__", {}, raising=False)
    assert pprint_out.output({"a": 1}) == "{'a': 1}"
    monkeypatch.setattr(pprint_out, "__opts__", {"output_indent": 4}, raising=False)
    assert pprint_out.output(["x"]) == "['x']"
