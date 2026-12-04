"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import salt.utils.roster_matcher as roster_matcher
from salt.utils.roster_matcher import RosterMatcher


def _opts(monkeypatch):
    opts = {"roster_defaults": {"user": "root"}}
    monkeypatch.setattr(roster_matcher, "__opts__", opts, raising=False)
    return opts


def test_regression_defaults_not_modified(monkeypatch):
    opts = _opts(monkeypatch)
    raw = {"db1": {"host": "10.0.0.2", "user": "admin"}}
    RosterMatcher(raw, "db1", "glob").get_data("db1")
    assert opts["roster_defaults"] == {"user": "root"}


def test_preservation_merged_data(monkeypatch):
    _opts(monkeypatch)
    raw = {"web1": "10.0.0.1", "db1": {"host": "10.0.0.2", "port": 2222}, "bad": 5}
    m = RosterMatcher(raw, "*", "glob")
    assert m.get_data("web1") == {"user": "root", "host": "10.0.0.1"}
    assert m.get_data("db1") == {"user": "root", "host": "10.0.0.2", "port": 2222}
    assert m.get_data("bad") is False
