"""Family-level splitting, SFT export, evaluation manifest, and leakage audit.

Usage (project root, Python 3.13):  python3 -m generator.export_sft

Reads data/raw/examples.jsonl (verified records only) and writes:
  data/splits/manifest.json            persistent family -> split mapping
  data/splits/{train,validation,test}.jsonl   rich records
  data/sft/{train,validation,test}.jsonl      chat-format records
  data/sft/train_augmented.jsonl       train rows plus training-only variants
  data/evaluation_manifest.jsonl       hidden tests + patch instructions
  data/splits/audit.json               split counts and cross-split audit
"""

import json
import sys

from generator import augment, config
from generator.prompt import render_user_prompt
from generator.schema import validate_example
from generator.splits import (
    SPLITS,
    assert_family_disjoint,
    coverage_audit,
    load_manifest,
    near_duplicate_audit,
    save_manifest,
    split_records,
    update_manifest,
)


def to_sft(record):
    return {
        "messages": [
            {"role": "system", "content": config.SFT_SYSTEM_PROMPT},
            {"role": "user", "content": render_user_prompt(record)},
            {"role": "assistant", "content": record["pull_request"]["diff"]},
        ]
    }


def eval_entry(record, split):
    v = record["verification"]
    return {
        "id": record["id"],
        "split": split,
        "template_family": record["provenance"]["template_family"],
        "base_commit": record["provenance"]["base_commit"],
        "source_file": record["provenance"]["source_file"],
        "bug_patch": v["bug_patch"],
        "reference_fix_patch": v["fix_patch"],
        "hidden_test_file": v["hidden_test_file"],
        "hidden_test_install_path": v["regression_test"],
        "regression_tests": v["regression_tests"],
        "preservation_tests": v["preservation_tests"],
        "expected_failure_regex": v["expected_failure_regex"],
        "test_command": [
            "python3", "-m", "nox", "-e", config.NOX_SESSION, "--", "<node ids>"],
        "instructions": (
            "1) git archive the pinned base_commit into a disposable directory; "
            "2) git apply bug_patch to obtain the buggy snapshot; "
            "3) copy hidden_test_file to hidden_test_install_path; "
            "4) git apply the candidate model diff (must apply cleanly); "
            "5) run test_command with regression_tests and preservation_tests from the "
            "repository root inside the sandbox (SKIP_REQUIREMENTS_INSTALL=1, no network); "
            "all must pass."
        ),
    }


def leak_check_prompt(record, user_prompt):
    """The SFT user prompt must not contain the PR text or the fixed code."""
    problems = []
    pr = record["pull_request"]
    for label, text in (("pr_title", pr["title"]), ("pr_description", pr["description"]),
                        ("diff", pr["diff"])):
        if text.strip() and text.strip() in user_prompt:
            problems.append(label)
    for line in pr["diff"].splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            code = line[1:].rstrip()
            if code.strip() and code in user_prompt.splitlines():
                problems.append(f"fixed line present: {code.strip()!r}")
    if record["provenance"]["mutation_type"] in user_prompt:
        problems.append("mutation_type")
    return problems


def main():
    records = []
    if config.RAW_EXAMPLES.exists():
        for line in config.RAW_EXAMPLES.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                errs = validate_example(rec)
                if errs:
                    print(f"invalid record {rec.get('id')}: {errs}", file=sys.stderr)
                    return 1
                records.append(rec)

    manifest = load_manifest(config.SPLIT_MANIFEST)
    manifest = update_manifest(
        manifest,
        [r["provenance"]["template_family"] for r in records],
        config.GLOBAL_SEED,
        config.RESERVED_TEST_FAMILIES,
    )
    config.SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    save_manifest(manifest, config.SPLIT_MANIFEST)

    split_map = split_records(records, manifest)
    assert_family_disjoint(split_map)

    coverage = coverage_audit(records, config.MAX_PER_SOURCE_FILE)
    if coverage["violations"]:
        print(f"per-file cap exceeded: {coverage['violations']}", file=sys.stderr)
        return 1

    config.SFT_DIR.mkdir(parents=True, exist_ok=True)
    prompt_problems = {}
    with open(config.EVAL_MANIFEST, "w") as ef:
        for split in SPLITS:
            with open(config.SPLITS_DIR / f"{split}.jsonl", "w") as rf, \
                 open(config.SFT_DIR / f"{split}.jsonl", "w") as sf:
                for rec in split_map[split]:
                    rf.write(json.dumps(rec, sort_keys=True) + "\n")
                    sft = to_sft(rec)
                    probs = leak_check_prompt(rec, sft["messages"][1]["content"])
                    if probs:
                        prompt_problems[rec["id"]] = probs
                    sf.write(json.dumps(sft, ensure_ascii=False) + "\n")
                    ef.write(json.dumps(eval_entry(rec, split), sort_keys=True) + "\n")

    # Training-only augmentation: train records plus their variants.
    variants = augment.load_issue_variants()
    train_ids = {r["id"] for r in split_map["train"]}
    not_train = sorted(set(variants) - train_ids)
    if not_train:
        print(f"issue variants exist for non-train records: {not_train}", file=sys.stderr)
        return 1

    def read_original(path):
        p = config.BASE_SNAPSHOT / path
        return p.read_text() if p.exists() else None

    def read_test(rec):
        return (config.PROJECT_ROOT / rec["verification"]["hidden_test_file"]).read_text()

    try:
        extra, aug_stats = augment.augment_train(
            split_map["train"], variants, read_original, read_test)
    except augment.AugmentationError as exc:
        print(f"augmentation failed: {exc}", file=sys.stderr)
        return 1
    if not config.BASE_SNAPSHOT.exists():
        print("warning: work/base missing; wide-excerpt variants skipped "
              "(run python3 -m generator.build preflight)", file=sys.stderr)
    with open(config.SFT_TRAIN_AUGMENTED, "w") as af:
        for rec in split_map["train"]:
            af.write(json.dumps(to_sft(rec), ensure_ascii=False) + "\n")
        for kind, rec in extra:
            sft = to_sft(rec)
            probs = leak_check_prompt(rec, sft["messages"][1]["content"])
            if probs:
                prompt_problems[f"{rec['id']}:{kind}"] = probs
            af.write(json.dumps(sft, ensure_ascii=False) + "\n")
    aug_stats["rows"] = len(split_map["train"]) + len(extra)

    audit = {
        "families_per_split": {
            s: sorted({r["provenance"]["template_family"] for r in split_map[s]}) for s in SPLITS
        },
        "examples_per_split": {s: len(split_map[s]) for s in SPLITS},
        "family_disjoint": True,
        "near_duplicates": near_duplicate_audit(
            split_map, lambda r: render_user_prompt(r)
        ),
        "prompt_leakage": prompt_problems,
        "coverage": coverage,
        "augmentation": aug_stats,
    }
    (config.SPLITS_DIR / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps({k: audit[k] for k in ("examples_per_split", "prompt_leakage",
                                             "augmentation")}, indent=2))
    print(f"near-duplicate findings: {len(audit['near_duplicates']['findings'])}")
    return 1 if prompt_problems else 0


if __name__ == "__main__":
    sys.exit(main())
