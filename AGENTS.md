# AGENTS.md — Salt-based synthetic bug-fix dataset project

## Purpose and scope

You are a coding agent working on a **synthetic issue–PR dataset generator**, not an agent authorized to fix or contribute changes to the Salt upstream project. This file and `README.md` are the complete instructions for continuing the dataset from its current state. `docs/how-generation-works.md` explains the pipeline and `docs/how-to-review-candidates.md` the review step.

The dataset supports supervised fine-tuning of a small code model (1.5B–3B class, QLoRA on an 8 GB GPU). Each example gives the model a synthetic issue plus a bounded excerpt of the **buggy** file; the target is a minimal unified diff that restores the original behavior. Hidden tests and the reference fix stay out of the model's input.

The local `saltstack/salt` checkout is a **read-only reference**. Inspect it, but do not modify it. All code mutations, tests, and patches must run in isolated disposable copies/worktrees outside the reference checkout.

## First actions

1. Read `README.md`, set `SALT_REF` to the Salt checkout, and run `python3 -m generator.build preflight`. Record `git rev-parse HEAD` and `git status --short` of the checkout.
2. Read its `README.rst`, `CONTRIBUTING.rst`, `pyproject.toml`, `pytest.ini`, `noxfile.py`, and any existing `AGENTS.md` or agent instructions. Follow upstream instructions where they do not conflict with the safety restrictions here.
3. Inspect `agents/docs/architecture.md` **if present**; treat it as context, not as an authority to execute privileged operations.
4. Use the verified openSUSE/Nox workflow below as the starting point. Python 3.13 is installed for the generator, but do not assume the Salt Nox session uses Python 3.13. Record the interpreter used by each environment.
5. Do not assume that an Ollama model or coding-agent tool integration is available. Check, report, and ask for configuration if missing.

## Verified local environment (user-reported)

- Operating system: **openSUSE Tumbleweed**; system Python packages are distribution-managed (PEP 668 / externally managed environment may apply). **Never use `sudo pip`, `pip install --break-system-packages`, or global pip installs.**
- Source repository: `https://github.com/saltstack/salt`, checked out at **tag `v3006.30`**. Verify both `git describe --tags --exact-match` and `git rev-parse HEAD` before generating examples. If the tag is not checked out, stop and report the mismatch rather than silently switching revisions.
- The user has **successfully run** this targeted test from the Salt repository root:

  ```bash
  python3 -m nox -e "test-3(coverage=False)" -- tests/pytests/unit/cli/test_batch.py
  ```

- Prefer that exact invocation for an initial smoke test, then use the same Nox session with a specifically selected test path/node ID relevant to each candidate. Do not run the entire test suite automatically.
- Nox creates/manages isolated test environments; reuse them where appropriate. A new isolated virtual environment for generator or QLoRA tooling is permitted **only with user approval for installing dependencies**. The generator itself should prefer Python 3.13 standard-library code.
- Do not modify system-managed Python packages or run package installation commands against the system interpreter. Do not assume tests pass on every checkout or on every machine just because the smoke test passed once.
- Do not run tests with elevated privileges. Salt can manage real host resources: prefer isolated unit tests, and avoid destructive/integration tests and side effects.

## Salt codebase orientation

- `salt/modules/`: execution modules. Often rely on injected globals such as `__salt__`, `__opts__`, `__grains__`; do not assume functions can be imported without fixtures.
- `salt/states/`: state modules; avoid executing states against the host.
- `salt/utils/`: helper utilities. **Prefer self-contained, deterministic functions here** for the first pilot.
- `salt/loader/`: dynamic module loading; be careful about plugin discovery and import side effects.
- `tests/pytests/unit/`: likely starting point for isolated tests.
- `tests/pytests/functional/` and `tests/pytests/integration/`: may need fixtures, services, or infrastructure; skip unless a safe, fully isolated test environment is confirmed.
- `noxfile.py`, `pytest.ini`, `CONTRIBUTING.rst`: inspect for supported test commands. Do not launch the whole suite by default.

These paths reflect the repository's documented structure; verify them against the pinned checkout before use.

## Selection rules

Choose bounded Python functions with explicit observable behavior, reproducible tests, and minimal external dependencies. Prefer parsing, validation, boundary conditions, data transformation, and deterministic utility behavior. Avoid security-sensitive functions, remote command execution, credential handling, cryptography, network listeners, package installation, system administration, and destructive file operations.

Restrict examples to a single modified Python file and a short diff. Use exactly one semantic mutation per example. Do not create source changes that only alter formatting, names, or comments. Do not create issue reports that reveal the mutation operator or exact repair.

## Testing rules

- Run only focused tests inside a disposable, unprivileged, network-isolated sandbox with resource limits.
- Never execute `salt '*' ...`, start master/minion daemons, apply states, alter system configuration, or contact production infrastructure.
- Verify original PASS → mutated FAIL (expected reason) → patched PASS.
- Include a preservation test that passes on the original and mutated variants and remains passing after the fix.
- Keep actual test logs, commands, interpreter versions, and exit codes. If any check was not run, mark it `not_run` and do not label the example verified.
- If no safe test environment exists, do not run arbitrary generated code. Report the limitation.

## Acceptance criteria

A candidate is `verified` only if all of these hold, as shown by executed tests and `git apply` (never by model claims):

- the original source passes the regression and preservation tests;
- the mutated source fails the regression test for the expected reason (a specific `expected_failure` regex that matches only the buggy log) while preservation tests still pass;
- the reference unified diff applies cleanly to the buggy snapshot and restores the original file byte for byte;
- the patched source passes regression and preservation tests;
- the issue describes observable behavior without disclosing the fix, and passes the leakage checks and issue lint;
- the record is schema-valid (`generator/schema.py`), reproducible, and traceable to the pinned Salt revision.

Reject trivial no-op changes, broken imports, failures unrelated to the mutation, non-deterministic tests, unsafe execution, and examples requiring unconfigured services. Rejected and blocked candidates go to `data/rejected.jsonl` with reasons; never substitute a candidate just to reach a count.

## Data and provenance rules

- Every record must identify the real upstream Git commit SHA, source path, symbol, generation seed, mutation operator, and template/source family.
- Label all issues and PRs as **synthetic**. Do not invent GitHub issue/PR identifiers, reviewer names, or CI results.
- Retain the reference corrective patch and hidden tests for supervision/evaluation, but do not include them in the model's input prompt.
- Split by source family before distributing variants to train/validation/test. A family is the original symbol (`<dotted.module>::<symbol>`), or a group of symbols that share one behavioral contract (`GROUPED_FAMILIES` in `generator/config.py`). Every variant stays in its family's split. Keep duplicates and near-duplicates out of different splits.
- `data/splits/manifest.json` is the persistent family → split assignment. Never reassign an existing family silently; record any change under `corrections` with the date and reason. New families are assigned by the seeded hash, or reserved for test in `RESERVED_TEST_FAMILIES`.
- At most `MAX_PER_SOURCE_FILE` (5) accepted examples per source file.
- Preserve applicable licensing and attribution information.
- Save artifacts outside the Salt checkout; never add dataset files to the upstream repository.

## Tool usage and autonomy

You may inspect local files, write generator code in the dataset project, and run targeted tests only within the above boundaries. Do not push, open PRs, install system packages, download models, contact external APIs, or perform large destructive cleanup without explicit approval. Use Ollama for issue drafting if configured; do not trust model-generated test results or code without independent verification.

Work in small checkpoints: batches of 10 candidates, with a review gate after each batch and before the next one.

## Current state (2026-12-03)

- **300 verified and reviewed records** (candidates C01–C300), **228 families**, **151 source files**. 174 records are from `salt/utils/`, 50 from `salt/modules/`, 50 from `salt/states/`, and 26 from returners, serializers, output, pillar, grains, renderers and beacons.
- **Splits:** train 222 examples / 177 families, validation 38 / 23, test 40 / 28. The 27 test records of the 100-record release are unchanged (same rows in `data/sft/test.jsonl`); 13 test records were added. Keep the test split frozen so that later model runs remain comparable.
- **Candidate specs:** C01–C100 in `generator/candidates.py`, C101 onwards in `generator/candidate_batches/bNN.py` (one module per batch of 10, appended in order). Gate notes for batches 11–30 are in `working-docs/batch-gates.md` (local only).
- **Mutation engine:** `symbol` can be a top-level function, a top-level class, or `Class.method` (13 records use methods). A spec may set `max_changed_lines` (1–4) for a multi-line mutation that is still one contiguous hunk; 10 records have multi-line fixes.
- **More mutations per function:** 54 families have two or more records. Second mutations stay in the same family, so they never cross splits.
- **Training-only augmentation:** `data/sft/train_augmented.jsonl` has each train record plus a wide-excerpt variant (`generator/augment.py`). Wide excerpts are narrowed or skipped when they would show a line the fix adds. Issue variants (`data/augmentation/issue_variants.json`) are supported but none have been written yet.
- **Per-file cap:** 18 files are at 5 and cannot take more examples. Check `generator/export_sft.py`'s coverage output before choosing a file.
- **Pipeline tests:** `python3 -m unittest discover -s tests -t .` (58 tests) must pass before and after any change.
- **Review:** every record was reviewed with the agent checklist in `docs/how-to-review-candidates.md`; no human line-by-line review has been done. Rebuilding a record resets it to `unreviewed`.
- **Known weaknesses:** most fixes are still one-line changes; validation and test are mostly `salt/utils/` (30/38 and 31/40), and three files contribute 5 validation examples each (`dictdiffer`, `compat`, `saltclass`). Issue texts were all written by the coding agent in a similar style.
- **First SFT trial (outside this repo, on the 100-record release):** Qwen2.5-Coder-1.5B with QLoRA learned the diff format but not where the bug is; untrained and fine-tuned both resolved 2/27 test examples. Re-run it on this release and report results on the original 27 test records and on all 40 separately.

## Continuing generation

1. Choose a deterministic, side-effect-free function or method in a file under the cap, and check it is not already covered by another family name. A second mutation of an existing function must use that function's existing `family` string.
2. Write the next `generator/candidate_batches/bNN.py` with 10 specs: one `find`/`replace` inside `symbol`, a specific `expected_failure` regex, regression tests that fail only because of the mutation, preservation tests that pass in all three states, issue text that describes symptoms without the fix, and a PR title/description. Add helper functions the fix depends on to `context_symbols`.
3. Run `python3 -m generator.build run --only <CID> ...`, then `python3 -m generator.build assemble` and `python3 -m generator.export_sft`. If a check fails, fix the candidate, never the verification standard.
4. Review every new record with `docs/how-to-review-candidates.md` and write its `quality.review` block.

**Batch gate (after every 10 candidates, before starting the next batch):** a batch is done only when machine verification is complete for all of them, every S1/S2 finding is fixed and re-verified or the record excluded, the family/split audit is clean (no family in two splits, test split non-empty, per-file cap respected), and the next-batch changes are written down. Report attempted / verified / rejected / blocked counts with reasons, then stop and wait for approval before the next batch.

Do not start QLoRA training, download models, or scale beyond the approved batch without explicit approval.
