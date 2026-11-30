"""Heuristic checks that an issue does not leak the mutation or the fix."""

import re

BANNED_TERMS = (
    "mutation",
    "mutate",
    "mutant",
    "synthetic bug",
    "injected",
    "reference patch",
    "reference fix",
    "the fix is",
    "should be changed to",
    "change line",
    "off-by-one",
    "off by one",
)

MUTATION_TYPE_LABELS = (
    "boundary_condition",
    "inverted_condition",
    "off_by_one",
    "missing_condition",
    "wrong_return",
    "missing_normalization",
    "swapped_operands",
    "exception_handling",
)

MIN_CODE_FRAGMENT = 8


def _norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def _diff_code_lines(diff):
    out = []
    for line in diff.splitlines():
        if line.startswith(("+++", "---", "@@")):
            continue
        if line.startswith(("+", "-")):
            code = line[1:].strip()
            if len(code) >= MIN_CODE_FRAGMENT:
                out.append(code)
    return out


def _assert_lines(test_source):
    out = []
    for line in test_source.splitlines():
        s = line.strip()
        if s.startswith("assert ") and len(s) >= MIN_CODE_FRAGMENT:
            out.append(s)
    return out


def issue_text(issue):
    parts = [
        issue.get("title", ""),
        issue.get("description", ""),
        issue.get("expected_behavior", ""),
        issue.get("actual_behavior", ""),
    ]
    parts.extend(issue.get("steps_to_reproduce", []))
    return "\n".join(parts)


def check_leakage(issue, fix_diff, test_source, mutation_type):
    """Return a list of human-readable leakage findings (empty = clean)."""
    text = issue_text(issue)
    norm = _norm(text)
    findings = []
    for term in BANNED_TERMS:
        if term in norm:
            findings.append(f"banned term: {term!r}")
    for label in MUTATION_TYPE_LABELS + (mutation_type,):
        if label and (label in norm or label.replace("_", " ") in norm):
            findings.append(f"mutation type label: {label!r}")
    for code in _diff_code_lines(fix_diff):
        if _norm(code) in norm:
            findings.append(f"diff line appears in issue: {code!r}")
    for line in _assert_lines(test_source):
        if _norm(line) in norm:
            findings.append(f"hidden test assertion appears in issue: {line!r}")
    return sorted(set(findings))
