"""Parse Nox/pytest console output into structured results."""

import re

_SUMMARY_RE = re.compile(r"^=+ (.+?) in [\d.]+s(?: \([^)]*\))? =+\s*$", re.M)
_COUNT_RE = re.compile(
    r"(\d+) (failed|passed|skipped|errors?|xfailed|xpassed|deselected|warnings?)"
)
_NOX_FAIL_RE = re.compile(r"Command python -m pytest .*? failed with exit code (\d+)")
_RESULT_RE = re.compile(r"^(\S+::\S+) (PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\b", re.M)


def parse(log_text):
    """Return dict(counts, results, pytest_exit_code, nox_session_ok).

    ``pytest_exit_code`` is taken from Nox's failure line, or 0 when the Nox
    session reports success, else None (unknown -> treat as not passed).
    """
    counts = {}
    summaries = _SUMMARY_RE.findall(log_text)
    if summaries:
        for n, kind in _COUNT_RE.findall(summaries[-1]):
            key = {"error": "errors", "warning": "warnings"}.get(kind, kind)
            counts[key] = counts.get(key, 0) + int(n)
    results = {}
    for node, outcome in _RESULT_RE.findall(log_text):
        results[node] = outcome
    m = _NOX_FAIL_RE.search(log_text)
    session_ok = bool(
        re.search(r"^nox > Session test-parametrized-.*? was successful", log_text, re.M)
    )
    if m:
        code = int(m.group(1))
    elif session_ok:
        code = 0
    else:
        code = None
    return {
        "counts": counts,
        "results": results,
        "pytest_exit_code": code,
        "nox_session_ok": session_ok,
    }


def all_passed(parsed, node_ids):
    c = parsed["counts"]
    return (
        parsed["pytest_exit_code"] == 0
        and c.get("failed", 0) == 0
        and c.get("errors", 0) == 0
        and c.get("skipped", 0) == 0
        and all(parsed["results"].get(n) == "PASSED" for n in node_ids)
        and c.get("passed", 0) == len(node_ids)
    )


def failed_as_expected(parsed, node_ids, log_text, expected_regex):
    """Tests failed (exit 1, no errors), every node FAILED, and reason matches."""
    c = parsed["counts"]
    return (
        parsed["pytest_exit_code"] == 1
        and c.get("errors", 0) == 0
        and all(parsed["results"].get(n) == "FAILED" for n in node_ids)
        and re.search(expected_regex, log_text, re.M) is not None
        and "ERROR collecting" not in log_text
    )


def passed_upstream(parsed):
    """Upstream tests: exit 0, at least one pass, no failures or errors.

    Skips are tolerated because upstream modules may skip on unavailable
    fixtures; skipped-only runs do not count as passing.
    """
    c = parsed["counts"]
    return (
        parsed["pytest_exit_code"] == 0
        and c.get("passed", 0) > 0
        and c.get("failed", 0) == 0
        and c.get("errors", 0) == 0
    )
