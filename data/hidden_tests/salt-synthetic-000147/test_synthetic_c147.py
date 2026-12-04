"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.roster_matcher import _tgt_set


def test_regression_comma_separated_targets():
    assert sorted(_tgt_set("web1,web2")) == ["web1", "web2"]


def test_preservation_single_and_iterable():
    assert _tgt_set("web1") == {"web1"}
    assert sorted(_tgt_set(["web1", "web2"])) == ["web1", "web2"]
