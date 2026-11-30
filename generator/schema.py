"""Strict, dependency-free validation of dataset records.

``validate_example`` checks accepted (verified) records for
``data/raw/examples.jsonl``; ``validate_rejected`` checks records for
``data/rejected.jsonl``. Both return a list of error strings (empty = valid).
"""

import re

ID_RE = re.compile(r"^salt-synthetic-\d{6}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CHECK_VALUES = (True, False, "not_run")
VERIFIED_CHECKS = (
    "original_passed",
    "buggy_regression_failed",
    "buggy_preservation_passed",
    "patched_passed",
    "patch_applied",
)


class _V:
    def __init__(self):
        self.errors = []

    def req(self, obj, key, types, path, nonempty=True):
        if not isinstance(obj, dict) or key not in obj:
            self.errors.append(f"{path}.{key}: missing")
            return None
        val = obj[key]
        allowed = types if isinstance(types, tuple) else (types,)
        # bool is a subclass of int; only accept it when asked for explicitly.
        if not isinstance(val, allowed) or (isinstance(val, bool) and bool not in allowed):
            self.errors.append(f"{path}.{key}: wrong type {type(val).__name__}")
            return None
        if nonempty and isinstance(val, (str, list, dict)) and not val:
            self.errors.append(f"{path}.{key}: empty")
        return val

    def nullable_str(self, obj, key, path):
        if key not in obj:
            self.errors.append(f"{path}.{key}: missing")
        elif obj[key] is not None and not (isinstance(obj[key], str) and obj[key]):
            self.errors.append(f"{path}.{key}: must be non-empty string or null")


def _check_diff(v, diff, path, source_file):
    if not isinstance(diff, str):
        return
    lines = diff.splitlines()
    if len(lines) < 4:
        v.errors.append(f"{path}: too short to be a unified diff")
        return
    if lines[0] != f"--- a/{source_file}" or lines[1] != f"+++ b/{source_file}":
        v.errors.append(f"{path}: headers must target a/{source_file} and b/{source_file}")
    if not lines[2].startswith("@@ "):
        v.errors.append(f"{path}: missing hunk header")
    files = {l for l in lines if l.startswith("+++ ")}
    if len(files) != 1:
        v.errors.append(f"{path}: must modify exactly one file")


def _common(v, rec):
    v.req(rec, "id", str, "$") and not ID_RE.match(rec["id"]) and v.errors.append(
        "$.id: bad format"
    )
    if rec.get("source_type") != "synthetic_mutation":
        v.errors.append("$.source_type: must be 'synthetic_mutation'")
    p = v.req(rec, "provenance", dict, "$")
    if p:
        if p.get("upstream_repository") != "https://github.com/saltstack/salt":
            v.errors.append("$.provenance.upstream_repository: unexpected")
        sha = v.req(p, "base_commit", str, "$.provenance")
        if sha and not SHA_RE.match(sha):
            v.errors.append("$.provenance.base_commit: not a 40-hex SHA")
        sf = v.req(p, "source_file", str, "$.provenance")
        if sf and (not sf.endswith(".py") or sf.startswith("/") or ".." in sf):
            v.errors.append("$.provenance.source_file: must be relative .py path")
        for k in ("symbol", "source_license", "generator_version",
                  "template_family", "mutation_type"):
            v.req(p, k, str, "$.provenance")
        v.req(p, "seed", int, "$.provenance")
        v.nullable_str(p, "generation_agent", "$.provenance")
        v.nullable_str(p, "generation_model", "$.provenance")
    return p


def validate_example(rec):
    v = _V()
    if not isinstance(rec, dict):
        return ["$: record must be an object"]
    p = _common(v, rec)
    source_file = p.get("source_file") if p else None

    issue = v.req(rec, "issue", dict, "$")
    if issue:
        for k in ("title", "description", "expected_behavior", "actual_behavior"):
            v.req(issue, k, str, "$.issue")
        steps = v.req(issue, "steps_to_reproduce", list, "$.issue")
        if steps and not all(isinstance(s, str) and s for s in steps):
            v.errors.append("$.issue.steps_to_reproduce: items must be non-empty strings")

    rb = v.req(rec, "repository_before", dict, "$")
    if rb:
        files = v.req(rb, "files", list, "$.repository_before")
        if files:
            if len(files) != 1:
                v.errors.append("$.repository_before.files: pilot allows exactly one file")
            for i, f in enumerate(files):
                fp = f"$.repository_before.files[{i}]"
                v.req(f, "path", str, fp)
                v.req(f, "content", str, fp)
                if f.get("path") != source_file:
                    v.errors.append(f"{fp}.path: must equal provenance.source_file")

    pr = v.req(rec, "pull_request", dict, "$")
    if pr:
        if pr.get("synthetic") is not True:
            v.errors.append("$.pull_request.synthetic: must be true")
        v.req(pr, "title", str, "$.pull_request")
        v.req(pr, "description", str, "$.pull_request")
        diff = v.req(pr, "diff", str, "$.pull_request")
        if diff and source_file:
            _check_diff(v, diff, "$.pull_request.diff", source_file)
        for forbidden in ("number", "url", "html_url", "merged_by", "reviewers"):
            if forbidden in pr:
                v.errors.append(f"$.pull_request.{forbidden}: must not be invented")

    ver = v.req(rec, "verification", dict, "$")
    if ver:
        if ver.get("status") != "verified":
            v.errors.append("$.verification.status: accepted records must be 'verified'")
        v.req(ver, "regression_test", str, "$.verification")
        pres = v.req(ver, "preservation_tests", list, "$.verification")
        if pres and not all(isinstance(t, str) and t for t in pres):
            v.errors.append("$.verification.preservation_tests: items must be strings")
        for k in VERIFIED_CHECKS:
            if ver.get(k) is not True:
                v.errors.append(f"$.verification.{k}: must be true for verified record")
        logs = v.req(ver, "logs", list, "$.verification")
        if logs:
            for lp in logs:
                if not isinstance(lp, str) or lp.startswith("/") or ".." in lp:
                    v.errors.append(f"$.verification.logs: bad relative path {lp!r}")

    q = v.req(rec, "quality", dict, "$")
    if q:
        v.req(q, "review_status", str, "$.quality")
        if q.get("leakage_checked") is not True:
            v.errors.append("$.quality.leakage_checked: must be true")
    return v.errors


def validate_rejected(rec):
    v = _V()
    if not isinstance(rec, dict):
        return ["$: record must be an object"]
    _common(v, rec)
    ver = v.req(rec, "verification", dict, "$")
    if ver:
        if ver.get("status") not in ("rejected", "blocked"):
            v.errors.append("$.verification.status: must be rejected or blocked")
        for k in VERIFIED_CHECKS:
            if ver.get(k) not in CHECK_VALUES:
                v.errors.append(f"$.verification.{k}: must be true/false/'not_run'")
    reasons = v.req(rec, "rejection_reasons", list, "$")
    if reasons and not all(isinstance(r, str) and r for r in reasons):
        v.errors.append("$.rejection_reasons: items must be non-empty strings")
    return v.errors
