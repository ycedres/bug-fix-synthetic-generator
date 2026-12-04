"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.logrotate import _is_logfile_token


def test_regression_relative_glob():
    assert _is_logfile_token("*.log")


def test_preservation_paths_and_directives():
    assert _is_logfile_token("/var/log/app.log")
    assert _is_logfile_token("~/logs/x.log")
    assert not _is_logfile_token("compress")
    assert not _is_logfile_token("missingok")
