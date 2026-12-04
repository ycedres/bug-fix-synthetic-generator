"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import contextlib
import io

from salt.utils.kickstart import parse_firewall


def test_regression_enabled_spelling():
    try:
        # argparse prints its usage message on errors; keep it out of the log.
        with contextlib.redirect_stderr(io.StringIO()):
            result = parse_firewall("firewall --enabled --ssh")
    except SystemExit as exc:
        result = f"SystemExit({exc.code})"
    assert result == {"enable": True, "ssh": True}


def test_preservation_other_options():
    assert parse_firewall("firewall --enable --port=22:tcp") == {"enable": True, "port": "22:tcp"}
    assert parse_firewall("firewall --disabled") == {"disable": True}
