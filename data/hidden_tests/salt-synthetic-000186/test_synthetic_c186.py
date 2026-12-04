"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.deb_postgres import _parse_pg_lscluster

LINE = "15 main 5432 online postgres /var/lib/postgresql/15/main /var/log/postgresql/postgresql-15-main.log"


def test_regression_port_is_int():
    assert _parse_pg_lscluster(LINE)["15/main"]["port"] == 5432


def test_preservation_other_fields():
    info = _parse_pg_lscluster(LINE)["15/main"]
    assert info["status"] == "online"
    assert info["user"] == "postgres"
    assert info["datadir"] == "/var/lib/postgresql/15/main"
    assert _parse_pg_lscluster("") == {}
