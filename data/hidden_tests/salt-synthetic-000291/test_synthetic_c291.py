"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.idem import _get_refs


def test_regression_sls_suffix_removed(tmp_path):
    sls = tmp_path / "web.sls"
    sls.write_text("{}")
    sources, refs = _get_refs([str(sls)], None)
    assert refs == ["web"]


def test_preservation_other_refs(tmp_path):
    other = tmp_path / "web.yaml"
    other.write_text("{}")
    sources, refs = _get_refs([str(other), "my.state"], "/srv/idem")
    assert refs == ["web.yaml", "my.state"]
    assert sources == ["file:///srv/idem", f"file://{tmp_path}"]
