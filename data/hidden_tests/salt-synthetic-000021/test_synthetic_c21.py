"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.files import guess_archive_type


def test_regression_tgz_is_tar():
    assert guess_archive_type("backup.tgz") == "tar"


def test_preservation_other_archives():
    assert guess_archive_type("backup.tar.gz") == "tar"
    assert guess_archive_type("backup.tar.bz2") == "tar"
    assert guess_archive_type("backup.zip") == "zip"
    assert guess_archive_type("backup.rar") == "rar"
    assert guess_archive_type("backup.txt") is None
