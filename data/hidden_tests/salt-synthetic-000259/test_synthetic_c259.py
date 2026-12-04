"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.xfs import _xr_to_keyset


def test_regression_value_trimmed():
    assert _xr_to_keyset("session id: abc-123") == "'session id': 'abc-123',"


def test_preservation_key_only():
    assert _xr_to_keyset("  media files:") == "'media files': "
