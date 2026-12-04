"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.pkgbuild import _get_missing_results


def test_regression_missing_dest_dir(tmp_path):
    missing = tmp_path / "does-not-exist"
    assert _get_missing_results(["b.rpm", "a.rpm"], str(missing)) == ["a.rpm", "b.rpm"]


def test_preservation_existing_dir(tmp_path):
    (tmp_path / "a.rpm").write_text("")
    assert _get_missing_results(["a.rpm", "b.rpm"], str(tmp_path)) == ["b.rpm"]
