"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.states.archive import _path_is_abs


def test_regression_none_is_accepted():
    result = _path_is_abs(None)
    assert result is True


def test_preservation_paths():
    assert _path_is_abs("/srv/archives") is True
    assert _path_is_abs("archives") is False
