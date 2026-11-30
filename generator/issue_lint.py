"""Heuristic lints for synthetic issue text.

This is a process gate, not a proof. It encodes the issue-text defects found during
manual review (unsupported documentation claims, stated repair conditions, absolute
scope, and generic fixed lines) so future candidates are rejected before the expensive
sandbox verification.

Severities:
  * ``error``   — reject the candidate.
  * ``warning`` — record in the accepted record and let review decide.
"""

import re

# "Per its docs" and friends assert a contract the student cannot verify.
_DOC_ERROR = re.compile(
    r"\b(per its docs?|the docs? say|according to the docs?|"
    r"documentation (?:says|states))\b",
    re.IGNORECASE,
)
# A weaker claim; acceptable if the excerpt really documents it.
_DOC_WARN = re.compile(r"\bdocumented to\b", re.IGNORECASE)

# Repair-style phrasing. These are errors because they describe the edit, not the
# observed behaviour.
_FIX_ERROR = (
    re.compile(r"\bshould only\b", re.IGNORECASE),
    re.compile(r"\bsame\b.{0,40}\bboth ends\b", re.IGNORECASE),
    re.compile(r"\bwrapped in the same\b.{0,40}\bboth ends\b", re.IGNORECASE),
    re.compile(r"\bthe (?:fix|repair) (?:is|should be)\b", re.IGNORECASE),
)
# Softer repair/implementation hints; review can accept or reject them.
_FIX_WARN = (
    re.compile(r"\bmust be\b", re.IGNORECASE),
    re.compile(r"\b(?:should check|ensure that|needs? to be)\b", re.IGNORECASE),
    re.compile(r"\bchange\b.{0,40}\bto\b", re.IGNORECASE),
)
# Absolute scope is often wider than the demonstrated reproduction.
_SCOPE = re.compile(r"\b(anything else|all other|every|never|always)\b", re.IGNORECASE)


def _issue_text(issue):
    parts = [issue.get("title", ""), issue.get("description", "")]
    parts.extend(issue.get("steps_to_reproduce", []))
    parts.append(issue.get("expected_behavior", ""))
    parts.append(issue.get("actual_behavior", ""))
    return "\n".join(str(p) for p in parts)


def _added_lines(fix_diff):
    out = []
    for line in fix_diff.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            code = line[1:].strip()
            if code:
                out.append(code)
    return out


def lint_issue(issue, excerpt_text, fix_diff):
    """Return a list of findings: {severity, rule, detail}."""
    findings = []
    text = _issue_text(issue)

    for match in _DOC_ERROR.finditer(text):
        findings.append({
            "severity": "error",
            "rule": "doc_claim",
            "detail": f"cites documentation ({match.group(0)!r}); state the observed contract instead",
        })
    for match in _DOC_WARN.finditer(text):
        findings.append({
            "severity": "warning",
            "rule": "doc_claim_weak",
            "detail": f"mentions documentation ({match.group(0)!r}); confirm the excerpt supports it",
        })

    for pattern in _FIX_ERROR:
        for match in pattern.finditer(text):
            findings.append({
                "severity": "error",
                "rule": "fix_condition",
                "detail": f"possible repair statement: {match.group(0)!r}",
            })
    for pattern in _FIX_WARN:
        for match in pattern.finditer(text):
            findings.append({
                "severity": "warning",
                "rule": "fix_condition_weak",
                "detail": f"possible implementation hint: {match.group(0)!r}",
            })

    for match in _SCOPE.finditer(text):
        findings.append({
            "severity": "warning",
            "rule": "scope",
            "detail": f"absolute scope word: {match.group(0)!r}",
        })

    excerpt_lines = {line.strip() for line in excerpt_text.splitlines() if line.strip()}
    for code in _added_lines(fix_diff):
        if len(code) >= 8 and code in excerpt_lines:
            findings.append({
                "severity": "warning",
                "rule": "generic_fixed_line",
                "detail": f"fixed line also appears elsewhere in the excerpt: {code!r}",
            })

    # Deduplicate while keeping order.
    seen, unique = set(), []
    for finding in findings:
        key = (finding["severity"], finding["rule"], finding["detail"])
        if key not in seen:
            seen.add(key)
            unique.append(finding)
    return unique


def errors(findings):
    return [f for f in findings if f["severity"] == "error"]


def warnings(findings):
    return [f for f in findings if f["severity"] == "warning"]
