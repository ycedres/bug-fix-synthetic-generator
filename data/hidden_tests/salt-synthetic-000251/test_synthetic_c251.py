"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.glassfish import _clean_data


def test_regression_pub_keys_removed():
    data = {"__pub_fun": "glassfish.create_jdbc_datasource", "name": "jdbc/app"}
    assert _clean_data(data) == {"name": "jdbc/app"}


def test_preservation_plain_keys_kept():
    assert _clean_data({"name": "jdbc/app", "pool": "p1"}) == {"name": "jdbc/app", "pool": "p1"}
