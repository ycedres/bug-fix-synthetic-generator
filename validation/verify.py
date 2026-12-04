"""Verify one candidate: original PASS -> buggy FAIL (expected) -> patched PASS.

All side effects are confined to a disposable workspace and the evidence
directory. The runner/workspace hooks are injectable for unit testing.
"""

import json
import os
import subprocess

from generator import config
from generator.mutate import MutationError, apply_mutation, unified_diff
from generator.redact import redact
from validation import pytest_log, sandbox

HIDDEN_TEST_DIR_IN_REPO = "tests/pytests/unit/utils"
INFRA_EXIT_CODES = (None, 3)  # unknown / pytest internal error -> blocked


def hidden_test_relpath(cid):
    return f"{HIDDEN_TEST_DIR_IN_REPO}/test_synthetic_{cid.lower()}.py"


def node_ids(cid, names):
    return [f"{hidden_test_relpath(cid)}::{n}" for n in names]


def git_apply(ws, patch_path, log_path):
    """Check and apply a patch in a non-git directory; return a run record."""
    records = []
    ok = True
    with open(log_path, "w") as log:
        for args in (["git", "apply", "--check", "--verbose"], ["git", "apply", "--verbose"]):
            cmd = args + [str(patch_path)]
            proc = subprocess.run(
                cmd, cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                env={"PATH": "/usr/bin:/bin", "GIT_CEILING_DIRECTORIES": str(ws.parent),
                     "HOME": str(ws)},
                check=False,
            )
            out = proc.stdout.decode("utf-8", errors="replace")
            log.write(redact(f"$ {' '.join(cmd)}  (cwd=<workspace>)\n{out}[exit {proc.returncode}]\n"))
            records.append({"command": redact(cmd), "exit_code": proc.returncode})
            if proc.returncode != 0:
                ok = False
                break
    return ok, records


def verify_candidate(
    spec,
    record_id,
    runner=sandbox.run_nox,
    workspace_factory=sandbox.fresh_workspace,
    destroy=sandbox.destroy_workspace,
    evidence_root=None,
):
    evidence_root = evidence_root or config.EVIDENCE_DIR
    ev = evidence_root / record_id
    ev.mkdir(parents=True, exist_ok=True)
    checks = {
        "original_passed": "not_run",
        "buggy_regression_failed": "not_run",
        "buggy_preservation_passed": "not_run",
        "patch_applied": "not_run",
        "patched_passed": "not_run",
    }
    result = {"checks": checks, "status": None, "reasons": [], "runs": [], "logs": []}

    def finish(status, reason=None):
        if reason:
            result["reasons"].append(reason)
        result["status"] = status
        meta = {k: v for k, v in result.items() if k not in ("original", "buggy")}
        meta["runs"] = [{k: v for k, v in r.items() if k != "output"} for r in result["runs"]]
        (ev / "verification.json").write_text(json.dumps(redact(meta), indent=2) + "\n")
        return result

    ws, home = workspace_factory(spec["cid"])
    try:
        src = ws / spec["source_file"]
        original = src.read_text()
        result["original"] = original
        try:
            mutated = apply_mutation(
                original, spec["symbol"], spec["find"], spec["replace"],
                spec.get("occurrence", 1), spec.get("max_changed_lines", 1),
            )
            bug_diff = unified_diff(spec["source_file"], original, mutated)
            fix_diff = unified_diff(spec["source_file"], mutated, original)
        except MutationError as exc:
            return finish("rejected", f"invalid mutation: {exc}")
        result["buggy"] = mutated
        result["bug_diff"] = bug_diff
        result["fix_diff"] = fix_diff
        (ev / "bug.patch").write_text(bug_diff)
        (ev / "fix.patch").write_text(fix_diff)

        test_rel = hidden_test_relpath(spec["cid"])
        (ws / test_rel).write_text(spec["test_source"])
        reg = node_ids(spec["cid"], spec["regression_tests"])
        pres = node_ids(spec["cid"], spec["preservation_tests"])
        result["regression_node_ids"] = reg
        result["preservation_node_ids"] = pres

        upstream_ids = list(spec.get("upstream_tests") or [])
        upstream = {
            "status": "not_run",
            "node_ids": upstream_ids,
            "reason": "no upstream test specified",
            "original_passed": "not_run",
            "buggy_passed": "not_run",
            "patched_passed": "not_run",
        }
        result["upstream"] = upstream

        def run(phase, kind, ids):
            log = ev / f"{phase}_{kind}.log"
            rec = runner(ws, home, ids, log)
            rec["phase"], rec["kind"] = phase, kind
            rec["parsed"] = pytest_log.parse(rec["output"])
            result["runs"].append(rec)
            result["logs"].append(rec["log"])
            return rec

        def infra_problem(rec):
            return rec["timed_out"] or rec["parsed"]["pytest_exit_code"] in INFRA_EXIT_CODES

        # Phase 1: original
        r1, r2 = run("original", "regression", reg), run("original", "preservation", pres)
        for r in (r1, r2):
            if infra_problem(r):
                return finish("blocked", f"original/{r['kind']}: no usable pytest result "
                                         f"(exit={r['parsed']['pytest_exit_code']}, "
                                         f"timeout={r['timed_out']})")
        ok = pytest_log.all_passed(r1["parsed"], reg) and pytest_log.all_passed(r2["parsed"], pres)
        checks["original_passed"] = ok
        if not ok:
            return finish("rejected", "hidden tests do not pass on the original source")

        # Optional extra evidence: upstream Salt tests for the target module.
        upstream_usable = False
        if upstream_ids:
            ru = run("original", "upstream", upstream_ids)
            if infra_problem(ru):
                upstream["reason"] = "original upstream: no usable pytest result"
            elif not pytest_log.passed_upstream(ru["parsed"]):
                upstream["reason"] = "upstream tests do not pass on the original source"
            else:
                upstream_usable = True
                upstream["original_passed"] = True
                upstream["reason"] = None

        # Phase 2: buggy
        src.write_text(mutated)
        r3, r4 = run("buggy", "regression", reg), run("buggy", "preservation", pres)
        for r in (r3, r4):
            if infra_problem(r):
                return finish("blocked", f"buggy/{r['kind']}: no usable pytest result")
        checks["buggy_regression_failed"] = pytest_log.failed_as_expected(
            r3["parsed"], reg, r3["output"], spec["expected_failure"]
        )
        checks["buggy_preservation_passed"] = pytest_log.all_passed(r4["parsed"], pres)
        if not checks["buggy_regression_failed"]:
            return finish("rejected", "regression test did not fail for the expected reason "
                                      "on the buggy source")
        if not checks["buggy_preservation_passed"]:
            return finish("rejected", "preservation tests do not pass on the buggy source")

        # Upstream results on the buggy state are recorded, not gated: the
        # mutation may or may not be covered by the upstream suite.
        if upstream_usable:
            rb = run("buggy", "upstream", upstream_ids)
            if not infra_problem(rb):
                upstream["buggy_passed"] = pytest_log.passed_upstream(rb["parsed"])

        # Phase 3: apply the corrective diff to the buggy snapshot
        ok, apply_runs = git_apply(ws, ev / "fix.patch", ev / "patch_apply.log")
        result["patch_apply_runs"] = apply_runs
        result["logs"].append(os.path.relpath(ev / "patch_apply.log", config.PROJECT_ROOT))
        restored = src.read_text() == original
        checks["patch_applied"] = ok and restored
        if not checks["patch_applied"]:
            return finish("rejected", "corrective diff did not apply cleanly / did not restore "
                                      "the original file")

        r5, r6 = run("patched", "regression", reg), run("patched", "preservation", pres)
        for r in (r5, r6):
            if infra_problem(r):
                return finish("blocked", f"patched/{r['kind']}: no usable pytest result")
        checks["patched_passed"] = (
            pytest_log.all_passed(r5["parsed"], reg) and pytest_log.all_passed(r6["parsed"], pres)
        )
        if not checks["patched_passed"]:
            return finish("rejected", "tests do not pass after applying the corrective diff")

        if upstream_usable:
            rp = run("patched", "upstream", upstream_ids)
            if infra_problem(rp):
                return finish("blocked", "patched/upstream: no usable pytest result")
            upstream["patched_passed"] = pytest_log.passed_upstream(rp["parsed"])
            if not upstream["patched_passed"]:
                return finish("rejected",
                              "upstream tests do not pass after applying the corrective diff")
            upstream["status"] = "passed"
        return finish("verified")
    finally:
        destroy(ws, home)
