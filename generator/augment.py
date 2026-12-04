"""Training-only augmentation of verified records.

Two kinds of extra SFT rows are produced for records in the **train** split
only; validation and test are never augmented, so evaluation is unchanged.

* **Wide excerpt.** The same record with ``WIDE_PADDING`` more lines of the
  buggy file on each side of the excerpt, so the model learns to find the
  bug in more surrounding code. The buggy file is rebuilt from the pristine
  snapshot plus the record's own excerpt and checked against the record's
  ``full_file_sha256`` before use. If the extra lines contain a line that the
  fix adds (for example an identical line in a neighbouring function), the
  padding is reduced step by step; if no padding avoids it, the record gets
  no wide variant.
* **Issue rewording.** Alternative issue texts for the same bug, read from
  ``data/augmentation/issue_variants.json`` (``{record_id: [issue, ...]}``).
  Each variant must pass the same leakage check and issue lint as the
  original issue.

Every augmented row is a variant of an existing record and stays in that
record's family and split. The target diff is always the record's verified
diff, unchanged.
"""

import copy
import hashlib
import json

from generator import config, issue_lint
from generator.leakage import check_leakage

WIDE_PADDING = 30
WIDE_PADDING_STEPS = (30, 20, 10, 5)
ISSUE_FIELDS = ("title", "description", "steps_to_reproduce", "expected_behavior",
                "actual_behavior")


class AugmentationError(ValueError):
    """Raised when an augmented variant cannot be built or fails a check."""


def rebuild_buggy_file(record, original_src):
    """Return the full buggy file for ``record``, verified by its sha256."""
    f = record["repository_before"]["files"][0]
    orig = original_src.splitlines(keepends=True)
    delta = f["total_lines"] - len(orig)
    start, end = f["start_line"], f["end_line"]
    excerpt_lines = f["content"].splitlines(keepends=True)
    if len(excerpt_lines) != end - start + 1:
        raise AugmentationError(f"{record['id']}: excerpt length does not match its line range")
    buggy = "".join(orig[: start - 1] + excerpt_lines + orig[end - delta:])
    if hashlib.sha256(buggy.encode()).hexdigest() != f["full_file_sha256"]:
        raise AugmentationError(f"{record['id']}: rebuilt buggy file does not match its sha256")
    return buggy


def widen(record, original_src, padding=WIDE_PADDING):
    """Copy of ``record`` whose excerpt has ``padding`` more lines on each side."""
    buggy = rebuild_buggy_file(record, original_src)
    lines = buggy.splitlines(keepends=True)
    f = record["repository_before"]["files"][0]
    start = max(1, f["start_line"] - padding)
    end = min(len(lines), f["end_line"] + padding)
    out = copy.deepcopy(record)
    nf = out["repository_before"]["files"][0]
    nf["start_line"], nf["end_line"] = start, end
    nf["content"] = "".join(lines[start - 1:end])
    return out


def fixed_lines(record):
    """Lines (with indentation) that the record's fix adds."""
    return {
        line[1:].rstrip()
        for line in record["pull_request"]["diff"].splitlines()
        if line.startswith("+") and not line.startswith("+++") and line[1:].strip()
    }


def widen_safely(record, original_src):
    """Widest variant whose excerpt contains no line the fix adds, or None."""
    added = fixed_lines(record)
    for padding in WIDE_PADDING_STEPS:
        wide = widen(record, original_src, padding)
        content = wide["repository_before"]["files"][0]["content"].splitlines()
        if not added.intersection(line.rstrip() for line in content):
            return wide
    return None


def check_issue_variant(record, issue, test_source, excerpt_text):
    """Return a list of problems with an alternative issue (empty = usable)."""
    problems = []
    missing = [k for k in ISSUE_FIELDS if not issue.get(k)]
    if missing:
        problems.append(f"missing fields: {missing}")
        return problems
    fix = record["pull_request"]["diff"]
    problems += check_leakage(issue, fix, test_source, record["provenance"]["mutation_type"])
    problems += [f"lint: {e}" for e in issue_lint.errors(
        issue_lint.lint_issue(issue, excerpt_text, fix))]
    if all(issue[k] == record["issue"][k] for k in ISSUE_FIELDS):
        problems.append("identical to the original issue")
    return problems


def with_issue(record, issue):
    out = copy.deepcopy(record)
    out["issue"] = {k: issue[k] for k in ISSUE_FIELDS}
    return out


def load_issue_variants(path=None):
    path = path or config.ISSUE_VARIANTS
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def augment_train(records, variants, read_original, read_test):
    """Build augmented variants for train records.

    ``read_original(path)`` returns the pristine source text (or None when the
    snapshot is unavailable); ``read_test(record)`` returns the hidden test
    source. Returns (variant_records, stats). Raises AugmentationError on any
    unusable variant, so a bad paraphrase fails the export instead of being
    silently dropped.
    """
    out = []
    stats = {"records": 0, "wide_excerpt": 0, "wide_excerpt_skipped": 0, "issue_variants": 0}
    for rec in records:
        stats["records"] += 1
        f = rec["repository_before"]["files"][0]
        original = read_original(f["path"])
        if original is not None:
            wide = widen_safely(rec, original)
            if wide is None:
                stats["wide_excerpt_skipped"] += 1
            else:
                out.append(("wide_excerpt", wide))
                stats["wide_excerpt"] += 1
        for i, issue in enumerate(variants.get(rec["id"], []), 1):
            problems = check_issue_variant(rec, issue, read_test(rec), f["content"])
            if problems:
                raise AugmentationError(f"{rec['id']} issue variant {i}: {problems}")
            out.append((f"issue_variant_{i}", with_issue(rec, issue)))
            stats["issue_variants"] += 1
    return out, stats
