"""Tests for the dataset pipeline itself (stdlib unittest; runs no Salt code).

Run: python3 -m unittest discover -s tests -v   (from the project root)
"""

import copy
import json
import pathlib
import subprocess
import tempfile
import unittest

from generator import config
from generator import issue_lint
from generator.candidates import CANDIDATES
from generator.leakage import check_leakage
from generator.mutate import (
    MutationError,
    apply_mutation,
    changed_line_numbers,
    diff_stats,
    excerpt,
    symbol_span,
    unified_diff,
)
from generator.prompt import render_user_prompt
from generator.schema import validate_example, validate_rejected
from generator import splits
from validation import pytest_log
from validation.verify import verify_candidate

SRC = '''import os


def keep():
    return 1


def target(value):
    """Doc."""
    if value > 0:
        return True
    return False


def other():
    if 2 > 0:
        return 3
'''

PASS_LOG = """nox > Running session test-parametrized-3(crypto=None, transport='zeromq', coverage=False)
tests/x.py::test_a PASSED
tests/x.py::test_b PASSED

============================== 2 passed in 0.10s ===============================
nox > Session test-parametrized-3(crypto=None, transport='zeromq', coverage=False) was successful in 2 seconds.
"""

FAIL_LOG = """tests/x.py::test_a FAILED
E       assert True is False
=========================== short test summary info ============================
FAILED tests/x.py::test_a - assert True is False
============================== 1 failed in 0.20s ===============================
nox > Command python -m pytest --rootdir /r -ra tests/x.py::test_a failed with exit code 1
nox > Session test-parametrized-3(crypto=None, transport='zeromq', coverage=False) failed.
"""

COLLECT_ERR_LOG = """==================================== ERRORS ====================================
_________________________ ERROR collecting tests/x.py __________________________
E   ImportError: boom
=============================== 1 error in 0.30s ===============================
nox > Command python -m pytest --rootdir /r tests/x.py::test_a failed with exit code 2
"""


class MutateTests(unittest.TestCase):
    def test_symbol_span(self):
        self.assertEqual(symbol_span(SRC, "target"), (8, 12))
        with self.assertRaises(MutationError):
            symbol_span(SRC, "missing")

    def test_symbol_span_class_and_method(self):
        src = "class Box:\n    size = 1\n\n    def grow(self, n):\n        return self.size + n\n\n\ndef free():\n    return 0\n"
        self.assertEqual(symbol_span(src, "Box"), (1, 5))
        self.assertEqual(symbol_span(src, "Box.grow"), (4, 5))
        for bad in ("Box.shrink", "free.grow", "Nope.grow"):
            with self.assertRaises(MutationError):
                symbol_span(src, bad)
        mutated = apply_mutation(src, "Box.grow", "self.size + n", "self.size - n")
        self.assertIn("self.size - n", mutated)
        with self.assertRaises(MutationError):
            apply_mutation(src, "Box.grow", "return 0", "return 1")

    def test_apply_valid_mutation(self):
        out = apply_mutation(SRC, "target", "value > 0", "value >= 0")
        self.assertIn("value >= 0", out)
        self.assertIn("if 2 > 0", out)  # other function untouched
        self.assertEqual(changed_line_numbers(SRC, out), [10])

    def test_occurrence_selects_nth_match_within_symbol(self):
        out = apply_mutation(SRC, "target", "return", "return not", occurrence=2)
        self.assertIn("return not False", out)
        self.assertIn("return True", out)

    def test_find_outside_symbol_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "2 > 0", "2 >= 0")

    def test_formatting_only_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "value > 0", "value>0")

    def test_comment_only_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", '    """Doc."""\n', '    """Doc."""  # hi\n')

    def test_multi_line_change_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "        return True\n    return False\n",
                           "        return False\n    return True\n")

    def test_multi_line_change_allowed_when_declared(self):
        out = apply_mutation(SRC, "target", "        return True\n    return False\n",
                             "        return False\n    return True\n", max_changed_lines=2)
        self.assertEqual(changed_line_numbers(SRC, out), [11, 12])
        fix = unified_diff("pkg/mod.py", out, SRC)
        self.assertEqual(diff_stats(fix), {"hunks": 1, "added": 2, "removed": 2})

    def test_multi_line_change_over_declared_limit_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "        return True\n    return False\n",
                           "        return False\n    return True\n", max_changed_lines=1)
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "value > 0", "value >= 0", max_changed_lines=9)

    def test_syntax_error_rejected(self):
        with self.assertRaises(MutationError):
            apply_mutation(SRC, "target", "value > 0", "value >")

    def test_diff_roundtrip_with_git_apply(self):
        buggy = apply_mutation(SRC, "target", "value > 0", "value >= 0")
        fix = unified_diff("pkg/mod.py", buggy, SRC)
        self.assertEqual(diff_stats(fix), {"hunks": 1, "added": 1, "removed": 1})
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            (p / "pkg").mkdir()
            (p / "pkg/mod.py").write_text(buggy)
            (p / "fix.patch").write_text(fix)
            env = {"PATH": "/usr/bin:/bin", "GIT_CEILING_DIRECTORIES": d, "HOME": d}
            r = subprocess.run(["git", "apply", "fix.patch"], cwd=d, env=env,
                               capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual((p / "pkg/mod.py").read_text(), SRC)

    def test_excerpt_bounds(self):
        start, end, text = excerpt(SRC, ["target"], padding=1)
        self.assertEqual((start, end), (7, 13))
        self.assertIn("def target", text)
        self.assertNotIn("def keep", text)


class LeakageTests(unittest.TestCase):
    ISSUE = {"title": "is_true says zero is true", "description": "Zero is true.",
             "steps_to_reproduce": [">>> is_true(0)"], "expected_behavior": "False",
             "actual_behavior": "True"}
    DIFF = "--- a/m.py\n+++ b/m.py\n@@ -1 +1 @@\n-    return value >= 0\n+    return value > 0\n"
    TEST = "def test_x():\n    assert is_true(0) is False\n"

    def test_clean(self):
        self.assertEqual(check_leakage(self.ISSUE, self.DIFF, self.TEST, "boundary_condition"), [])

    def test_detects_terms_code_and_asserts(self):
        bad = dict(self.ISSUE, description="Mutation: use `return value > 0` boundary condition."
                   " assert is_true(0) is False")
        found = " ".join(check_leakage(bad, self.DIFF, self.TEST, "boundary_condition"))
        self.assertIn("mutation", found)
        self.assertIn("diff line", found)
        self.assertIn("boundary_condition", found)
        self.assertIn("assertion", found)


def make_valid_record():
    return {
        "id": "salt-synthetic-000001",
        "source_type": "synthetic_mutation",
        "provenance": {
            "upstream_repository": "https://github.com/saltstack/salt",
            "base_commit": "b037a58a115e56369f05c81ca9f5acb65eaf984a",
            "source_file": "salt/utils/data.py", "symbol": "is_true",
            "source_license": "Apache-2.0", "generator_version": "0.1.0", "seed": 1,
            "template_family": "fam", "mutation_type": "boundary_condition",
            "generation_agent": None, "generation_model": None,
        },
        "issue": dict(LeakageTests.ISSUE),
        "repository_before": {"files": [{"path": "salt/utils/data.py", "content": "x\n",
                                         "excerpt": True, "start_line": 1, "end_line": 1,
                                         "total_lines": 1}]},
        "pull_request": {"synthetic": True, "title": "t", "description": "d",
                         "diff": "--- a/salt/utils/data.py\n+++ b/salt/utils/data.py\n"
                                 "@@ -1 +1 @@\n-a\n+b\n"},
        "verification": {"status": "verified", "regression_test": "t.py",
                         "preservation_tests": ["t.py::p"], "original_passed": True,
                         "buggy_regression_failed": True, "buggy_preservation_passed": True,
                         "patched_passed": True, "patch_applied": True,
                         "logs": ["data/evidence/x/a.log"]},
        "quality": {"review_status": "unreviewed", "leakage_checked": True},
    }


class SchemaTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_example(make_valid_record()), [])

    def assertInvalid(self, mutate):
        rec = make_valid_record()
        mutate(rec)
        self.assertNotEqual(validate_example(rec), [])

    def test_invalid_variants(self):
        self.assertInvalid(lambda r: r["provenance"].pop("base_commit"))
        self.assertInvalid(lambda r: r["provenance"].update(base_commit="abc"))
        self.assertInvalid(lambda r: r["provenance"].update(seed=True))
        self.assertInvalid(lambda r: r["verification"].update(status="rejected"))
        self.assertInvalid(lambda r: r["verification"].update(patched_passed="not_run"))
        self.assertInvalid(lambda r: r["verification"].update(logs=["/abs/path.log"]))
        self.assertInvalid(lambda r: r["pull_request"].update(number=123))
        self.assertInvalid(lambda r: r["pull_request"].update(synthetic=False))
        self.assertInvalid(lambda r: r["pull_request"].update(
            diff=r["pull_request"]["diff"] + "--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n"))
        self.assertInvalid(lambda r: r["quality"].update(leakage_checked=False))
        self.assertInvalid(lambda r: r["issue"].update(steps_to_reproduce=[]))
        self.assertInvalid(lambda r: r["repository_before"]["files"][0].update(path="o.py"))

    def test_rejected_schema(self):
        rec = make_valid_record()
        for k in ("issue", "repository_before", "pull_request", "quality"):
            rec.pop(k)
        rec["verification"] = {"status": "blocked", "original_passed": "not_run",
                               "buggy_regression_failed": "not_run",
                               "buggy_preservation_passed": "not_run",
                               "patched_passed": "not_run", "patch_applied": "not_run"}
        rec["rejection_reasons"] = ["timeout"]
        self.assertEqual(validate_rejected(rec), [])
        rec["verification"]["status"] = "verified"
        self.assertNotEqual(validate_rejected(rec), [])


class PytestLogTests(unittest.TestCase):
    def test_pass(self):
        p = pytest_log.parse(PASS_LOG)
        self.assertEqual(p["pytest_exit_code"], 0)
        self.assertTrue(pytest_log.all_passed(p, ["tests/x.py::test_a", "tests/x.py::test_b"]))
        self.assertFalse(pytest_log.all_passed(p, ["tests/x.py::test_a"]))  # count mismatch

    def test_fail(self):
        p = pytest_log.parse(FAIL_LOG)
        self.assertEqual(p["pytest_exit_code"], 1)
        self.assertEqual(p["counts"], {"failed": 1})
        ids = ["tests/x.py::test_a"]
        self.assertTrue(pytest_log.failed_as_expected(p, ids, FAIL_LOG, r"^E\s+assert True"))
        self.assertFalse(pytest_log.failed_as_expected(p, ids, FAIL_LOG, r"IndexError"))
        self.assertFalse(pytest_log.all_passed(p, ids))

    def test_collection_error_is_not_expected_failure(self):
        p = pytest_log.parse(COLLECT_ERR_LOG)
        self.assertEqual(p["pytest_exit_code"], 2)
        self.assertEqual(p["counts"], {"errors": 1})
        self.assertFalse(pytest_log.failed_as_expected(p, ["tests/x.py::test_a"],
                                                       COLLECT_ERR_LOG, r"ImportError"))

    def test_unknown_exit(self):
        self.assertIsNone(pytest_log.parse("garbage")["pytest_exit_code"])

    def test_upstream_allows_skips_but_not_empty(self):
        log = (
            "tests/x.py::test_a PASSED\n"
            "tests/x.py::test_b SKIPPED\n"
            "===== 1 passed, 1 skipped in 0.1s =====\n"
            "nox > Session test-parametrized-3(x) was successful in 1 seconds.\n"
        )
        self.assertTrue(pytest_log.passed_upstream(pytest_log.parse(log)))
        all_skipped = (
            "tests/x.py::test_a SKIPPED\n"
            "===== 1 skipped in 0.1s =====\n"
            "nox > Session test-parametrized-3(x) was successful in 1 seconds.\n"
        )
        self.assertFalse(pytest_log.passed_upstream(pytest_log.parse(all_skipped)))


def _rec(id_, fam, diff="d", title="t"):
    r = make_valid_record()
    r["id"] = id_
    r["provenance"]["template_family"] = fam
    r["provenance"]["symbol"] = fam
    r["pull_request"]["diff"] = diff
    r["issue"]["title"] = title
    return r


class SplitTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(splits.assign_split("fam", 1), splits.assign_split("fam", 1))
        self.assertIn(splits.assign_split("fam", 1), splits.SPLITS)

    def test_ratio_roughly_80_10_10(self):
        got = [splits.assign_split(f"f{i}", 7) for i in range(5000)]
        self.assertAlmostEqual(got.count("train") / 5000, 0.8, delta=0.03)
        self.assertAlmostEqual(got.count("test") / 5000, 0.1, delta=0.03)

    def test_manifest_never_reassigns(self):
        m = {"seed": 1, "families": {"a": "test"}}
        m = splits.update_manifest(m, ["a", "b"], seed=999)
        self.assertEqual(m["families"]["a"], "test")
        self.assertEqual(m["seed"], 1)
        self.assertEqual(m["families"]["b"], splits.assign_split("b", 1))

    def test_reserved_family_goes_to_test(self):
        m = splits.update_manifest({"seed": None, "families": {}}, ["x", "y"],
                                   seed=1, reserved=("y",))
        self.assertEqual(m["families"]["y"], "test")
        self.assertIn("y", m["reserved_test_families"])

    def test_manifest_adds_new_reservations(self):
        m = {"seed": 1, "families": {"a": "train"},
             "reserved_test_families": ["old"]}
        m = splits.update_manifest(m, ["a", "b"], seed=1, reserved=("b",))
        self.assertEqual(m["reserved_test_families"], ["b", "old"])
        self.assertEqual(m["families"]["b"], "test")

    def test_coverage_cap(self):
        recs = [_rec("salt-synthetic-%06d" % i, "fam") for i in range(1, 6)]
        for r in recs:
            r["provenance"]["source_file"] = "salt/utils/a.py"
        cov = splits.coverage_audit(recs, 4)
        self.assertEqual(cov["violations"], {"salt/utils/a.py": 5})
        self.assertEqual(cov["per_family"], {"fam": 5})

    def test_variants_stay_with_family(self):
        recs = [_rec("salt-synthetic-00000%d" % i, "fam%d" % (i % 3)) for i in range(1, 7)]
        m = splits.update_manifest({"seed": None, "families": {}},
                                   [r["provenance"]["template_family"] for r in recs], 5)
        sm = splits.split_records(recs, m)
        self.assertTrue(splits.assert_family_disjoint(sm))
        bad = {"train": [recs[0]], "validation": [], "test": [recs[0]]}
        with self.assertRaises(AssertionError):
            splits.assert_family_disjoint(bad)

    def test_near_duplicate_audit(self):
        a = _rec("salt-synthetic-000001", "a", diff="x" * 100, title="one")
        b = _rec("salt-synthetic-000002", "b", diff="x" * 99 + "y", title="two")
        out = splits.near_duplicate_audit({"train": [a], "validation": [], "test": [b]},
                                          lambda r: r["issue"]["title"])
        kinds = {f["kind"] for f in out["findings"]}
        self.assertIn("diff", kinds)
        self.assertEqual(out["cross_split_pairs"], 1)


class VerifierTests(unittest.TestCase):
    """Drive verify_candidate with a fake sandbox runner."""

    SPEC = {
        "cid": "T01", "source_file": "pkg/mod.py", "symbol": "target",
        "find": "value > 0", "replace": "value >= 0", "occurrence": 1,
        "expected_failure": r"^E\s+assert True is False",
        "regression_tests": ["test_regression"], "preservation_tests": ["test_preservation"],
        "test_source": "def test_regression():\n    pass\n",
    }

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def factory(self, cid):
        ws = self.root / "ws"
        (ws / "pkg").mkdir(parents=True)
        (ws / "tests/pytests/unit/utils").mkdir(parents=True)
        (ws / "pkg/mod.py").write_text(SRC)
        return ws, self.root / "home"

    def make_runner(self, behaviour):
        def runner(ws, home, ids, log_path):
            buggy = "value >= 0" in (ws / "pkg/mod.py").read_text()
            if "regression" in ids[0]:
                kind = "regression"
            elif "preservation" in ids[0]:
                kind = "preservation"
            else:
                kind = "upstream"
            out = behaviour(buggy, kind, ids)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text(out or "")
            return {"argv_in_sandbox": ["nox"], "nox_exit_code": 0, "timed_out": out is None,
                    "duration_s": 0.1, "log": str(log_path), "output": out or ""}
        return runner

    @staticmethod
    def passing(ids):
        lines = "".join(f"{i} PASSED\n" for i in ids)
        return (lines + f"===== {len(ids)} passed in 0.1s =====\n"
                "nox > Session test-parametrized-3(x) was successful in 1 seconds.\n")

    @staticmethod
    def failing(ids):
        lines = "".join(f"{i} FAILED\n" for i in ids)
        return (lines + "E       assert True is False\n"
                f"===== {len(ids)} failed in 0.1s =====\n"
                "nox > Command python -m pytest x failed with exit code 1\n")

    def run_verify(self, behaviour, spec=None):
        spec = spec or copy.deepcopy(self.SPEC)
        return verify_candidate(spec, "salt-synthetic-999999",
                                runner=self.make_runner(behaviour),
                                workspace_factory=self.factory,
                                destroy=lambda ws, home: None,
                                evidence_root=self.root / "ev")

    def test_verified_path(self):
        res = self.run_verify(lambda buggy, kind, ids:
                              self.failing(ids) if buggy and kind == "regression"
                              else self.passing(ids))
        self.assertEqual(res["status"], "verified", res["reasons"])
        self.assertTrue(all(v is True for v in res["checks"].values()))
        self.assertEqual(len(res["runs"]), 6)
        self.assertEqual((self.root / "ws/pkg/mod.py").read_text(), SRC)  # patch restored
        saved = json.loads((self.root / "ev/salt-synthetic-999999/verification.json").read_text())
        self.assertEqual(saved["status"], "verified")

    def test_regression_not_failing_is_rejected(self):
        res = self.run_verify(lambda buggy, kind, ids: self.passing(ids))
        self.assertEqual(res["status"], "rejected")
        self.assertIs(res["checks"]["buggy_regression_failed"], False)
        self.assertEqual(res["checks"]["patched_passed"], "not_run")

    def test_preservation_failing_on_buggy_is_rejected(self):
        res = self.run_verify(lambda buggy, kind, ids:
                              self.failing(ids) if buggy else self.passing(ids))
        self.assertEqual(res["status"], "rejected")
        self.assertIs(res["checks"]["buggy_preservation_passed"], False)

    def test_original_failure_is_rejected(self):
        res = self.run_verify(lambda buggy, kind, ids: self.failing(ids))
        self.assertEqual(res["status"], "rejected")
        self.assertIs(res["checks"]["original_passed"], False)

    def test_timeout_is_blocked(self):
        res = self.run_verify(lambda buggy, kind, ids: None)
        self.assertEqual(res["status"], "blocked")
        self.assertEqual(res["checks"]["original_passed"], "not_run")

    def test_invalid_mutation_rejected_without_running(self):
        spec = dict(self.SPEC, find="does-not-exist")
        res = verify_candidate(spec, "salt-synthetic-999998",
                               runner=lambda *a: self.fail("runner must not be called"),
                               workspace_factory=self.factory, destroy=lambda w, h: None,
                               evidence_root=self.root / "ev")
        self.assertEqual(res["status"], "rejected")

    def test_upstream_passed_is_recorded(self):
        spec = dict(self.SPEC, upstream_tests=["tests/up/test_mod.py::test_u"])
        res = self.run_verify(lambda buggy, kind, ids:
                              self.failing(ids) if buggy and kind == "regression"
                              else self.passing(ids), spec=spec)
        self.assertEqual(res["status"], "verified", res["reasons"])
        self.assertEqual(res["upstream"]["status"], "passed")
        self.assertEqual(len(res["runs"]), 9)

    def test_upstream_original_failure_is_not_run(self):
        spec = dict(self.SPEC, upstream_tests=["tests/up/test_mod.py::test_u"])
        res = self.run_verify(lambda buggy, kind, ids:
                              self.failing(ids) if kind == "upstream"
                              else self.failing(ids) if buggy and kind == "regression"
                              else self.passing(ids), spec=spec)
        self.assertEqual(res["status"], "verified", res["reasons"])
        self.assertEqual(res["upstream"]["status"], "not_run")
        self.assertIn("original source", res["upstream"]["reason"])

    def test_upstream_buggy_failure_does_not_gate(self):
        spec = dict(self.SPEC, upstream_tests=["tests/up/test_mod.py::test_u"])
        calls = {"n": 0}

        def behaviour(buggy, kind, ids):
            if kind == "upstream":
                calls["n"] += 1
                return self.failing(ids) if calls["n"] == 2 else self.passing(ids)
            return self.failing(ids) if buggy and kind == "regression" else self.passing(ids)

        res = self.run_verify(behaviour, spec=spec)
        self.assertEqual(res["status"], "verified", res["reasons"])
        self.assertIs(res["upstream"]["buggy_passed"], False)
        self.assertEqual(res["upstream"]["status"], "passed")

    def test_upstream_patched_failure_is_rejected(self):
        spec = dict(self.SPEC, upstream_tests=["tests/up/test_mod.py::test_u"])
        calls = {"n": 0}

        def behaviour(buggy, kind, ids):
            if kind == "upstream":
                calls["n"] += 1
                return self.failing(ids) if calls["n"] == 3 else self.passing(ids)
            return self.failing(ids) if buggy and kind == "regression" else self.passing(ids)

        res = self.run_verify(behaviour, spec=spec)
        self.assertEqual(res["status"], "rejected")
        self.assertIn("after applying", res["reasons"][0])


class ExportTests(unittest.TestCase):
    def test_sft_shape_and_no_pr_leak(self):
        from generator import export_sft
        rec = make_valid_record()
        rec["pull_request"]["title"] = "UNIQUE PR TITLE"
        rec["pull_request"]["description"] = "UNIQUE PR DESCRIPTION"
        sft = export_sft.to_sft(rec)
        self.assertEqual([m["role"] for m in sft["messages"]], ["system", "user", "assistant"])
        self.assertEqual(sft["messages"][2]["content"], rec["pull_request"]["diff"])
        user = sft["messages"][1]["content"]
        self.assertNotIn("UNIQUE PR", user)
        self.assertNotIn("boundary_condition", user)
        self.assertNotIn("<|", user)  # no model-specific chat tokens
        json.loads(json.dumps(sft))
        self.assertEqual(export_sft.leak_check_prompt(rec, user), [])
        self.assertIn("pr_title", export_sft.leak_check_prompt(rec, user + "UNIQUE PR TITLE"))

    def test_prompt_contains_issue_and_excerpt(self):
        rec = make_valid_record()
        user = render_user_prompt(rec)
        self.assertIn(rec["issue"]["title"], user)
        self.assertIn("lines 1-1 of 1", user)


class IssueLintTests(unittest.TestCase):
    C02_OLD = (
        "`salt.utils.stringutils.human_to_bytes()` converts sizes such as \"30MB\". "
        "Per its docs, two-letter suffixes like KB/MB/GB are interpreted as binary "
        "multiples (powers of 1024) unless `handle_metric=True` is passed, in which "
        "case they are decimal (powers of 1000). The behaviour I see is reversed: "
        "the default call produces decimal values and passing handle_metric=True "
        "produces binary ones."
    )
    C04_OLD = (
        "`salt.utils.stringutils.is_quoted()` should only report a quote character "
        "when the string is wrapped in the *same* quote at both ends. Strings that "
        "merely begin with a quote are treated as quoted, so `dequote()` chops off "
        "the first and last characters of values like '\"unterminated'."
    )

    def test_old_c02_doc_claim_is_an_error(self):
        findings = issue_lint.lint_issue({"description": self.C02_OLD}, "", "")
        self.assertTrue(any(f["severity"] == "error" and f["rule"] == "doc_claim"
                            for f in findings), findings)

    def test_old_c04_fix_condition_is_an_error(self):
        findings = issue_lint.lint_issue({"description": self.C04_OLD}, "", "")
        self.assertTrue(any(f["severity"] == "error" and f["rule"] == "fix_condition"
                            for f in findings), findings)

    def test_generic_fixed_line_is_a_warning(self):
        findings = issue_lint.lint_issue(
            {"description": "plain"}, "    return False\n", "+    return False\n")
        self.assertTrue(any(f["rule"] == "generic_fixed_line" for f in findings))
        self.assertEqual(issue_lint.errors(findings), [])

    def test_absolute_scope_is_a_warning(self):
        findings = issue_lint.lint_issue({"description": "anything else raises"}, "", "")
        self.assertTrue(any(f["rule"] == "scope" for f in findings))


@unittest.skipUnless(config.BASE_SNAPSHOT.exists(), "pristine snapshot not created")
class CandidateSpecTests(unittest.TestCase):
    def test_every_candidate_is_a_valid_single_mutation_without_leakage(self):
        cids, fams = set(), set()
        for spec in CANDIDATES:
            src = (config.BASE_SNAPSHOT / spec["source_file"]).read_text()
            max_lines = spec.get("max_changed_lines", 1)
            buggy = apply_mutation(src, spec["symbol"], spec["find"], spec["replace"],
                                   spec.get("occurrence", 1), max_lines)
            fix = unified_diff(spec["source_file"], buggy, src)
            st = diff_stats(fix)
            self.assertEqual(st["hunks"], 1, spec["cid"])
            self.assertLessEqual(st["added"] + st["removed"], 2 * max_lines, spec["cid"])
            self.assertEqual(check_leakage(spec["issue"], fix, spec["test_source"],
                                           spec["mutation_type"]), [], spec["cid"])
            self.assertTrue(spec["regression_tests"] and spec["preservation_tests"])
            for name in spec["regression_tests"] + spec["preservation_tests"]:
                self.assertIn(f"def {name}(", spec["test_source"], spec["cid"])
            compile(spec["test_source"], spec["cid"], "exec")
            _, _, ex = excerpt(buggy, spec["context_symbols"], config.EXCERPT_PADDING)
            self.assertEqual(
                issue_lint.errors(issue_lint.lint_issue(spec["issue"], ex, fix)),
                [],
                spec["cid"],
            )
            cids.add(spec["cid"])
            fams.add(spec["family"])
        self.assertEqual(len(cids), len(CANDIDATES))
        self.assertGreaterEqual(len(CANDIDATES), 10)


class SandboxArgTests(unittest.TestCase):
    def test_proc_mount_is_conditional(self):
        from validation import sandbox

        orig = sandbox.proc_mount_supported
        try:
            sandbox.proc_mount_supported = lambda: True
            self.assertIn("--proc", sandbox.bwrap_command("/ws", "/home", ["true"]))
            sandbox.proc_mount_supported = lambda: False
            self.assertNotIn("--proc", sandbox.bwrap_command("/ws", "/home", ["true"]))
        finally:
            sandbox.proc_mount_supported = orig


class RedactTests(unittest.TestCase):
    """Committed evidence must not contain machine-specific absolute paths."""

    def test_paths_become_placeholders(self):
        from generator.redact import redact
        salt = str(config.SALT_REF)
        root = str(config.PROJECT_ROOT)
        home = str(pathlib.Path.home())
        text = (f"--rootdir {salt} -- {salt}/salt/utils/json.py\n"
                f"git apply {root}/data/evidence/x/fix.patch\n{home}/other")
        out = redact(text)
        self.assertNotIn(salt, out)
        self.assertNotIn(root, out)
        self.assertNotIn(home, out)
        self.assertIn("--rootdir $SALT_REF -- $SALT_REF/salt/utils/json.py", out)
        self.assertIn("$PROJECT_ROOT/data/evidence/x/fix.patch", out)
        self.assertIn("~/other", out)

    def test_relative_paths_and_structures(self):
        from generator.redact import redact
        rel = "salt/utils/json.py:46: ValueError"
        self.assertEqual(redact(rel), rel)
        data = {"cmd": [str(config.PROJECT_ROOT) + "/work/ws_C01", "--x"], "n": 3}
        self.assertEqual(redact(data), {"cmd": ["$PROJECT_ROOT/work/ws_C01", "--x"], "n": 3})


if __name__ == "__main__":
    unittest.main()


class AugmentTests(unittest.TestCase):
    ORIG = "".join(f"x{i} = {i}\n" for i in range(1, 41)) + (
        "def f(v):\n"
        "    if v > 0:\n"
        "        return 1\n"
        "    return 0\n"
    ) + "".join(f"y{i} = {i}\n" for i in range(1, 41))

    def _record(self, find, replace, max_lines=1):
        import hashlib
        from generator.mutate import excerpt
        buggy = apply_mutation(self.ORIG, "f", find, replace, max_changed_lines=max_lines)
        start, end, text = excerpt(buggy, ["f"], 2)
        return {
            "id": "salt-synthetic-999999",
            "issue": {"title": "f() returns 1 for zero", "description": "f(0) gives 1.",
                      "steps_to_reproduce": [">>> f(0)"], "expected_behavior": "0",
                      "actual_behavior": "1"},
            "provenance": {"mutation_type": "boundary_condition"},
            "pull_request": {"diff": unified_diff("m.py", buggy, self.ORIG)},
            "repository_before": {"files": [{
                "path": "m.py", "content": text, "excerpt": True, "start_line": start,
                "end_line": end, "total_lines": len(buggy.splitlines()),
                "full_file_sha256": hashlib.sha256(buggy.encode()).hexdigest()}]},
        }, buggy

    def test_rebuild_matches_buggy_file(self):
        from generator.augment import rebuild_buggy_file
        rec, buggy = self._record("v > 0", "v >= 0")
        self.assertEqual(rebuild_buggy_file(rec, self.ORIG), buggy)

    def test_rebuild_handles_line_count_change(self):
        from generator.augment import rebuild_buggy_file
        rec, buggy = self._record("    if v > 0:\n        return 1\n", "    return 1\n", max_lines=2)
        self.assertEqual(rebuild_buggy_file(rec, self.ORIG), buggy)

    def test_rebuild_rejects_wrong_original(self):
        from generator.augment import AugmentationError, rebuild_buggy_file
        rec, _ = self._record("v > 0", "v >= 0")
        with self.assertRaises(AugmentationError):
            rebuild_buggy_file(rec, self.ORIG.replace("x1 = 1", "x1 = 2"))

    def test_widen_adds_context_and_keeps_target(self):
        from generator.augment import widen
        rec, buggy = self._record("v > 0", "v >= 0")
        wide = widen(rec, self.ORIG, padding=10)
        f, w = rec["repository_before"]["files"][0], wide["repository_before"]["files"][0]
        self.assertEqual(w["start_line"], f["start_line"] - 10)
        self.assertEqual(w["end_line"], f["end_line"] + 10)
        self.assertIn(f["content"], w["content"])
        self.assertEqual(wide["pull_request"]["diff"], rec["pull_request"]["diff"])
        self.assertEqual(f["start_line"], rec["repository_before"]["files"][0]["start_line"])

    def test_issue_variant_leak_is_reported(self):
        from generator.augment import check_issue_variant
        rec, _ = self._record("v > 0", "v >= 0")
        ok = {"title": "Zero input gives the wrong result", "description": "Calling f(0) yields 1.",
              "steps_to_reproduce": [">>> f(0)"], "expected_behavior": "It yields 0.",
              "actual_behavior": "It yields 1."}
        ex = rec["repository_before"]["files"][0]["content"]
        self.assertEqual(check_issue_variant(rec, ok, "", ex), [])
        leaky = dict(ok, description="Calling f(0) yields 1 because of `if v > 0:`.")
        self.assertTrue(check_issue_variant(rec, leaky, "", ex))
        self.assertTrue(check_issue_variant(rec, dict(rec["issue"]), "", ex))

    def test_augment_train_raises_on_bad_variant(self):
        from generator.augment import AugmentationError, augment_train
        rec, _ = self._record("v > 0", "v >= 0")
        bad = {rec["id"]: [dict(rec["issue"])]}
        with self.assertRaises(AugmentationError):
            augment_train([rec], bad, lambda p: self.ORIG, lambda r: "")
        out, stats = augment_train([rec], {}, lambda p: self.ORIG, lambda r: "")
        self.assertEqual([k for k, _ in out], ["wide_excerpt"])
        self.assertEqual(stats["wide_excerpt"], 1)

    def test_widen_safely_avoids_fixed_line_in_neighbour(self):
        import hashlib
        from generator.augment import augment_train, widen_safely
        from generator.mutate import excerpt

        def build(gap):
            twin = "def g(v):\n    if v > 0:\n        return 2\n    return 0\n"
            orig = ("".join(f"x{i} = {i}\n" for i in range(1, 41)) + twin
                    + "".join(f"z{i} = {i}\n" for i in range(gap))
                    + "def f(v):\n    if v > 0:\n        return 1\n    return 0\n"
                    + "".join(f"y{i} = {i}\n" for i in range(1, 41)))
            buggy = apply_mutation(orig, "f", "v > 0", "v >= 0")
            start, end, text = excerpt(buggy, ["f"], 2)
            rec = {"id": "salt-synthetic-999998",
                   "pull_request": {"diff": unified_diff("m.py", buggy, orig)},
                   "repository_before": {"files": [{
                       "path": "m.py", "content": text, "excerpt": True,
                       "start_line": start, "end_line": end,
                       "total_lines": len(buggy.splitlines()),
                       "full_file_sha256": hashlib.sha256(buggy.encode()).hexdigest()}]}}
            return rec, orig

        rec, orig = build(15)
        wide = widen_safely(rec, orig)
        self.assertIsNotNone(wide)
        self.assertNotIn("    if v > 0:", wide["repository_before"]["files"][0]["content"].splitlines())
        self.assertGreater(len(wide["repository_before"]["files"][0]["content"]),
                           len(rec["repository_before"]["files"][0]["content"]))
        rec, orig = build(0)
        self.assertIsNone(widen_safely(rec, orig))
        out, stats = augment_train([rec], {}, lambda p: orig, lambda r: "")
        self.assertEqual(out, [])
        self.assertEqual(stats["wide_excerpt_skipped"], 1)
