"""Pilot driver: preflight, per-candidate verification, record assembly.

Usage (from the project root, Python 3.13):
    python3 -m generator.build preflight
    python3 -m generator.build run --only C01
    python3 -m generator.build run --only C02 C03 ...
    python3 -m generator.build assemble
"""

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tarfile
import io

from generator import GENERATOR_VERSION, config, issue_lint
from generator.candidates import CANDIDATES
from generator.leakage import check_leakage
from generator.mutate import MutationError, apply_mutation, excerpt, unified_diff
from generator.schema import validate_example, validate_rejected


def _git(*args):
    return subprocess.run(
        ["git", "-C", str(config.SALT_REF), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False,
    )


def _out(cmd):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, check=False, timeout=30)
        return p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {exc}"


def preflight():
    """Verify pinned revision, clean tree, snapshot, sandbox, Nox venv."""
    problems = []
    tag = _git("describe", "--tags", "--exact-match").stdout.strip()
    sha = _git("rev-parse", "HEAD").stdout.strip()
    status = _git("status", "--short").stdout
    if tag != config.EXPECTED_TAG:
        problems.append(f"checked-out tag is {tag!r}, expected {config.EXPECTED_TAG}")
    if sha != config.EXPECTED_SHA:
        problems.append(f"HEAD is {sha}, expected {config.EXPECTED_SHA}")
    if status.strip():
        problems.append("reference checkout is not clean")
    if not shutil.which("bwrap") or not shutil.which("prlimit"):
        problems.append("bwrap/prlimit not available: no sandbox")
    venv_py = config.NOX_VENV / "bin" / "python"
    if not venv_py.exists():
        problems.append(f"Nox venv missing: {config.NOX_VENV}")

    if not config.BASE_SNAPSHOT.exists():
        config.BASE_SNAPSHOT.mkdir(parents=True)
        arch = subprocess.run(["git", "-C", str(config.SALT_REF), "archive", "--format=tar",
                               "HEAD"], stdout=subprocess.PIPE, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(arch)) as tf:
            tf.extractall(config.BASE_SNAPSHOT, filter="data")

    env = {
        "salt_tag": tag,
        "salt_head": sha,
        "salt_status_short": status,
        "host_os": _out(["sh", "-c", ". /etc/os-release && echo \"$PRETTY_NAME\""]),
        "kernel": platform.release(),
        "generator_python": sys.version.split()[0],
        "nox_version": _out([sys.executable, "-m", "nox", "--version"]),
        "nox_session": config.NOX_SESSION,
        # Relative to the checkout's parent so the value reads "salt/.nox/..."
        # whether the checkout is ./salt or comes from SALT_REF.
        "nox_venv": str(config.NOX_VENV.relative_to(config.SALT_REF.parent)),
        "nox_venv_python": _out([str(venv_py), "--version"]),
        "pytest_version": _out([str(venv_py), "-m", "pytest", "--version"]),
        "bwrap_version": _out(["bwrap", "--version"]),
        "git_version": _out(["git", "--version"]),
        "generation_agent": config.GENERATION_AGENT,
        "generation_model": config.GENERATION_MODEL,
        "ollama": "binary present (client 0.33.1) but server not running; not used",
        "problems": problems,
    }
    config.EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    (config.EVIDENCE_DIR / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    return env


def record_id_for(index):
    return f"salt-synthetic-{index:06d}"


def _check_values(checks):
    return {k: checks[k] for k in (
        "original_passed", "buggy_regression_failed", "buggy_preservation_passed",
        "patched_passed", "patch_applied")}


def build_one(spec, index, verifier=None):
    """Leakage pre-check, sandboxed verification, record construction."""
    from validation.verify import hidden_test_relpath, verify_candidate

    verifier = verifier or verify_candidate
    rid = record_id_for(index)
    seed = config.GLOBAL_SEED + index
    ev = config.EVIDENCE_DIR / rid
    ev.mkdir(parents=True, exist_ok=True)

    provenance = {
        "upstream_repository": config.UPSTREAM_REPOSITORY,
        "base_commit": config.EXPECTED_SHA,
        "base_tag": config.EXPECTED_TAG,
        "source_file": spec["source_file"],
        "symbol": spec["symbol"],
        "source_symbol": f"{spec['source_file']}::{spec['symbol']}",
        "source_license": config.SOURCE_LICENSE,
        "generator_version": GENERATOR_VERSION,
        "seed": seed,
        "template_family": spec["family"],
        "candidate_id": spec["cid"],
        "mutation_type": spec["mutation_type"],
        "mutation_selection": "agent_specified_site",
        "issue_template_version": config.ISSUE_TEMPLATE_VERSION,
        "generation_agent": config.GENERATION_AGENT,
        "generation_model": config.GENERATION_MODEL,
    }
    base = {"id": rid, "source_type": "synthetic_mutation", "provenance": provenance}

    def rejected(status, reasons, checks=None, extra=None):
        rec = dict(base)
        rec["verification"] = {"status": status, **(_check_values(checks) if checks else {
            k: "not_run" for k in ("original_passed", "buggy_regression_failed",
                                   "buggy_preservation_passed", "patched_passed",
                                   "patch_applied")})}
        rec["rejection_reasons"] = reasons
        rec["issue"] = spec["issue"]
        if extra:
            rec.update(extra)
        errs = validate_rejected(rec)
        if errs:
            raise RuntimeError(f"invalid rejected record for {rid}: {errs}")
        (ev / "record.json").write_text(json.dumps(rec, indent=2) + "\n")
        return rec

    # Leakage pre-check (cheap; no execution needed).
    original_src = (config.BASE_SNAPSHOT / spec["source_file"]).read_text()
    try:
        buggy_src = apply_mutation(original_src, spec["symbol"], spec["find"],
                                   spec["replace"], spec.get("occurrence", 1),
                                   spec.get("max_changed_lines", 1))
        fix_diff = unified_diff(spec["source_file"], buggy_src, original_src)
    except MutationError as exc:
        return rejected("rejected", [f"invalid mutation: {exc}"])
    leaks = check_leakage(spec["issue"], fix_diff, spec["test_source"], spec["mutation_type"])
    if leaks:
        return rejected("rejected", [f"issue leakage: {l}" for l in leaks])

    # Issue-text lint: enforce the lessons from manual review before spending a
    # verification run. Warnings are kept in the accepted record for the reviewer.
    _, _, excerpt_text = excerpt(buggy_src, spec["context_symbols"], config.EXCERPT_PADDING)
    lint_findings = issue_lint.lint_issue(spec["issue"], excerpt_text, fix_diff)
    lint_errors = issue_lint.errors(lint_findings)
    if lint_errors:
        return rejected(
            "rejected",
            [f"issue lint {f['rule']}: {f['detail']}" for f in lint_errors],
        )
    lint_warnings = issue_lint.warnings(lint_findings)

    result = verifier(spec, rid)
    logs = result["logs"]
    if result["status"] != "verified":
        return rejected(result["status"], result["reasons"], result["checks"],
                        {"evidence": {"logs": logs,
                                      "verification_json": f"data/evidence/{rid}/verification.json"}})

    # Persist hidden tests separately from model inputs.
    hdir = config.HIDDEN_TESTS_DIR / rid
    hdir.mkdir(parents=True, exist_ok=True)
    test_rel_in_repo = hidden_test_relpath(spec["cid"])
    (hdir / pathlib_name(test_rel_in_repo)).write_text(spec["test_source"])

    start, end, content = excerpt(result["buggy"], spec["context_symbols"],
                                  config.EXCERPT_PADDING)
    runs = [{
        "phase": r["phase"], "kind": r["kind"], "command": r["argv_in_sandbox"],
        "cwd": "<salt repo root (disposable copy mounted at reference path)>",
        "nox_exit_code": r["nox_exit_code"],
        "pytest_exit_code": r["parsed"]["pytest_exit_code"],
        "counts": r["parsed"]["counts"], "duration_s": r["duration_s"], "log": r["log"],
    } for r in result["runs"]]

    rec = dict(base)
    rec["issue"] = spec["issue"]
    rec["repository_before"] = {"files": [{
        "path": spec["source_file"],
        "content": content,
        "excerpt": True,
        "start_line": start,
        "end_line": end,
        "total_lines": len(result["buggy"].splitlines()),
        "full_file_sha256": hashlib.sha256(result["buggy"].encode()).hexdigest(),
    }]}
    rec["pull_request"] = {
        "synthetic": True,
        "title": spec["pr"]["title"],
        "description": spec["pr"]["description"],
        "diff": result["fix_diff"],
    }
    rec["verification"] = {
        "status": "verified",
        "regression_test": test_rel_in_repo,
        "regression_tests": result["regression_node_ids"],
        "preservation_tests": result["preservation_node_ids"],
        "expected_failure_regex": spec["expected_failure"],
        **_check_values(result["checks"]),
        "runs": runs,
        "patch_apply": result.get("patch_apply_runs", []),
        "logs": logs,
        "bug_patch": f"data/evidence/{rid}/bug.patch",
        "fix_patch": f"data/evidence/{rid}/fix.patch",
        "hidden_test_file": f"data/hidden_tests/{rid}/{pathlib_name(test_rel_in_repo)}",
        "environment": "data/evidence/environment.json",
    }
    if spec.get("upstream_tests"):
        rec["verification"]["upstream"] = result.get("upstream")
    rec["quality"] = {"review_status": "unreviewed", "leakage_checked": True,
                      "leakage_findings": [],
                      "issue_lint": {"version": "issue-lint-v1",
                                     "warnings": lint_warnings}}
    errs = validate_example(rec)
    if errs:
        return rejected("rejected", [f"schema: {e}" for e in errs], result["checks"])
    (ev / "record.json").write_text(json.dumps(rec, indent=2) + "\n")
    return rec


def pathlib_name(rel):
    return rel.rsplit("/", 1)[-1]


def assemble():
    """Collect per-candidate record.json files into the JSONL outputs."""
    accepted, rejected = [], []
    for index, spec in enumerate(CANDIDATES, 1):
        p = config.EVIDENCE_DIR / record_id_for(index) / "record.json"
        if not p.exists():
            continue
        rec = json.loads(p.read_text())
        if rec.get("verification", {}).get("status") == "verified":
            errs = validate_example(rec)
            if errs:
                raise RuntimeError(f"{rec['id']}: {errs}")
            accepted.append(rec)
        else:
            errs = validate_rejected(rec)
            if errs:
                raise RuntimeError(f"{rec['id']}: {errs}")
            rejected.append(rec)
    config.RAW_EXAMPLES.parent.mkdir(parents=True, exist_ok=True)
    with open(config.RAW_EXAMPLES, "w") as f:
        for r in accepted:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    with open(config.REJECTED, "w") as f:
        for r in rejected:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return accepted, rejected


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight")
    r = sub.add_parser("run")
    r.add_argument("--only", nargs="+", required=True, help="candidate ids, e.g. C01")
    sub.add_parser("assemble")
    args = ap.parse_args(argv)

    if args.cmd == "preflight":
        env = preflight()
        print(json.dumps(env, indent=2))
        return 1 if env["problems"] else 0
    if args.cmd == "run":
        env = preflight()
        if env["problems"]:
            print("PREFLIGHT FAILED:", env["problems"], file=sys.stderr)
            return 2
        wanted = set(args.only)
        for index, spec in enumerate(CANDIDATES, 1):
            if spec["cid"] in wanted:
                rec = build_one(spec, index)
                st = rec["verification"]["status"]
                why = "; ".join(rec.get("rejection_reasons", []))
                print(f"{spec['cid']} {rec['id']} {st} {why}")
        return 0
    if args.cmd == "assemble":
        a, r = assemble()
        print(f"accepted={len(a)} rejected_or_blocked={len(r)}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
