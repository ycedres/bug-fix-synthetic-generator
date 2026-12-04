# How the synthetic Salt bug-fix generation process works

This document explains the pipeline in this repository end to end. It is a
walkthrough of the actual code (`generator/`, `validation/`, `generator/export_sft.py`)
and the artifacts under `data/`. It is descriptive, not a specification change.

The short version:

> This is **not** a random bug miner. A human or coding agent writes a small
> candidate specification (which function, one textual mutation, hidden tests,
> an issue text). The pipeline then **proves** that candidate is usable by
> executing tests in a sandbox in three states: original, buggy, patched. Only
> proven candidates are written to the verified JSONL, split by source family,
> and exported as chat-format SFT records.

The code that runs the proof is the product here. Candidate authoring is
currently manual/agent-driven.

---

## 1. Big picture

```
                     salt/ (read-only v3006.30 checkout)
                                   |
                    git archive HEAD (once, preflight)
                                   v
                          work/base/  (pristine snapshot)
                                   |
          +------------------------+------------------------+
          |                                                 |
   generator/candidates.py                          validation/sandbox.py
   (one hand-authored spec per                      (bwrap + prlimit + Nox)
    candidate: mutation, tests,                          |
    issue, PR text)                                      v
          |                                   work/ws_Cxx + work/home_Cxx
          v                                                 |
   generator/build.py  ------------------------> validation/verify.py
   preflight / run / assemble                    6 pytest runs + git apply
          |                                                 |
          |                                                 v
          |                                     data/evidence/<record-id>/
          |                                     logs, patches, record.json
          v
   data/raw/examples.jsonl  (verified only)
   data/rejected.jsonl      (rejected/blocked + reasons)
          |
          v
   generator/export_sft.py
          |
          +--> data/hidden_tests/<record-id>/
          +--> data/splits/{train,validation,test}.jsonl   (family-level)
          +--> data/sft/{train,validation,test}.jsonl      (chat format)
          +--> data/evaluation_manifest.jsonl              (hidden tests)
          +--> data/splits/audit.json                      (leakage audit)
```

The reference checkout under `salt/` is never written to. The snapshot is
created with `git archive HEAD` and all experiments run on disposable copies.

---

## 2. The five components

| Component | Files | Responsibility |
|---|---|---|
| Candidate definitions | `generator/candidates.py` | Human/agent-authored specs: target symbol, one mutation, hidden tests, expected failure, issue, PR text. |
| Mutation engine | `generator/mutate.py` | Applies one text replacement inside a symbol and validates it is a single semantic change; makes diffs and excerpts. |
| Verifier | `validation/verify.py`, `validation/sandbox.py`, `validation/pytest_log.py` | Runs original/buggy/patched tests inside bubblewrap and applies the fix patch; parses pytest output. |
| Record builder | `generator/build.py`, `generator/schema.py`, `generator/leakage.py` | Preflight, leakage pre-check, verification orchestration, record construction, schema validation, assembly. |
| Exporter | `generator/export_sft.py`, `generator/prompt.py`, `generator/splits.py` | Family-level splits, SFT chat export, evaluation manifest, leakage/near-duplicate audit. |

Supporting config: `generator/config.py` pins the tag/SHA, paths, seed,
sandbox limits, license string, and generation metadata.

---

## 3. Stage 0: preflight

Entry point: `python3 -m generator.build preflight` or the implicit preflight
inside `run`.

`preflight()` in `generator/build.py:43`:

1. Verifies `git describe --tags --exact-match` equals `v3006.30`.
2. Verifies `git rev-parse HEAD` equals `b037a58a115e56369f05c81ca9f5acb65eaf984a`.
3. Verifies `git status --short` is empty.
4. Verifies `bwrap` and `prlimit` exist and the pre-existing Nox venv exists
   (`salt/.nox/test-parametrized-3-crypto-none-transport-zeromq-coverage-false`).
5. Creates `work/base/` from `git archive HEAD` if missing.
6. Writes `data/evidence/environment.json` with host, tool, interpreter, and
   generation metadata. Unknown values are reported, not invented.

If any check fails, `run` stops before doing any work. The pinned values live
in `generator/config.py:11-20`.

Why this matters: every record's provenance is tied to this exact commit, so a
different checkout cannot silently produce records that claim this SHA.

---

## 4. Stage 1: candidate specification

A candidate is a Python dict. C01–C100 are in `CANDIDATES` in
`generator/candidates.py` (the first is at `generator/candidates.py:23`).
C101 onwards are in `generator/candidate_batches/bNN.py`, one module per batch
of 10; `generator/candidates.py` appends them with `load_batches()`. Batch
modules are loaded in sorted order and are only ever appended, because a
record's id comes from its position in the combined list. The fields:

| Field | Meaning |
|---|---|
| `cid` | Short candidate ID (`C01`...), used in workspace and hidden test names. |
| `family` | Source family, e.g. `salt.utils.data::is_true`. Drives splitting later. |
| `source_file` | Relative path in the Salt tree. |
| `symbol` | Function to mutate: a top-level function, or `Class.method` for a method of a top-level class. |
| `context_symbols` | Functions included in the prompt excerpt. |
| `mutation_type` | Bucket such as `boundary_condition`, `off_by_one`. Provenance only. |
| `find` / `replace` | One textual replacement, applied only inside `symbol`. |
| `occurrence` | Which occurrence of `find` inside the symbol (default 1). |
| `max_changed_lines` | Optional, 1–4 (default 1). Allows a multi-line mutation; the changed lines must still form one contiguous block. |
| `expected_failure` | Regex that must match the buggy regression failure log. |
| `regression_tests` | Test function names that must pass originally and fail when buggy. |
| `preservation_tests` | Test names that must pass in all three states. |
| `test_source` | Full hidden pytest file content. |
| `issue` | Synthetic title, description, repro steps, expected/actual behavior. |
| `pr` | Synthetic PR title and description (the diff is generated, not authored). |

Important nuance: mutation sites are **agent-specified**, not sampled randomly.
`provenance.mutation_selection` records `"agent_specified_site"`. The global
seed (`20261122`) is used for split assignment; per-record seed is
`GLOBAL_SEED + index`.

Candidate selection policy is stated at the top of `generator/candidates.py`:
deterministic, side-effect-free helpers, no loader dunders, I/O, network,
crypto, credentials, or privileged operations. C01–C100 are all under
`salt/utils/`. From C101 the pool also includes pure helpers in `salt/modules/`,
`salt/states/`, `salt/returners/`, `salt/serializers/`, `salt/output/`,
`salt/pillar/`, `salt/grains/`, `salt/renderers/` and `salt/beacons/`: functions
that do not use `__salt__`, `__opts__` (unless the hidden test injects it with
`monkeypatch`), files outside `tmp_path`, subprocesses, or the network.

The 10 pilot candidates target `salt/utils/data.py`, `stringutils.py`,
`args.py`, and `dictupdate.py`.

---

## 5. Stage 2: leakage pre-check (before any execution)

`build_one()` (`generator/build.py:102`) first does a cheap static check:

1. Read the original file from `work/base`.
2. Apply the mutation with `apply_mutation`.
3. Build the corrective diff (buggy -> original).
4. Call `check_leakage(issue, fix_diff, test_source, mutation_type)`.

`generator/leakage.py:70` rejects an issue if it contains:

- banned phrases like `mutation`, `injected`, `the fix is`, `off-by-one`;
- any mutation-type label, e.g. `boundary_condition`;
- any changed code line from the diff (normalized, minimum length 8);
- any hidden-test `assert` line (normalized).

This catches verbatim leaks. It does not catch paraphrased hints; that is
explicitly a heuristic.

A leakage hit becomes a `rejected` record with a reason. No tests are run.

---

## 6. Stage 3: mutation application and validation

`generator/mutate.py:33` `apply_mutation` enforces all of:

- `find` is non-empty and occurs at the requested occurrence **inside** the
  target function or method (`symbol_span` in `generator/mutate.py`).
- The mutated module still parses.
- The AST actually changes, so formatting-only and comment-only edits are
  rejected (`ast.dump` comparison).
- Between 1 and `max_changed_lines` lines (default 1, at most 4) are changed,
  added, or removed, and they form one contiguous block, so the fix is a
  single hunk.
- Every changed line is inside the target symbol.

The result is used in two directions:

- `bug.patch`: original -> buggy (`unified_diff` in `generator/mutate.py:93`).
- `fix.patch`: buggy -> original, which is the SFT assistant target.

Because the diff is generated from the same mutation that is tested, the patch
and the executed buggy state cannot drift apart.

---

## 7. Stage 4: sandboxed verification

The core is `verify_candidate` in `validation/verify.py:49`.

### 7.1 Workspace setup

`sandbox.fresh_workspace(name)` (`validation/sandbox.py:94`) deletes any old
`work/ws_<cid>` and `work/home_<cid>`, copies `work/base` into the workspace,
and creates a throwaway HOME. The workspace is disposable and removed in a
`finally` block.

The hidden test is written into the workspace at
`tests/pytests/unit/utils/test_synthetic_<cid>.py`.

### 7.2 The three phases and six runs

Each phase runs the regression tests and the preservation tests separately,
so six Nox invocations per candidate:

| Phase | File state | Regression expectation | Preservation expectation |
|---|---|---|---|
| original | pristine upstream | PASS | PASS |
| buggy | mutated | FAIL with expected reason | PASS |
| patched | fix.patch applied (restores original) | PASS | PASS |

The phases are ordered and short-circuit:

1. **Original.** If either run has no usable pytest result, status is
   `blocked`. If tests do not pass, status is `rejected`.
2. **Buggy.** Write the mutated source into the workspace. Regression must
   fail for the expected reason; preservation must still pass. Otherwise
   `rejected`.
3. **Patch.** `git apply --check` then `git apply` the `fix.patch` in the
   workspace (`git_apply` at `validation/verify.py:27`). The file must become
   byte-identical to the original. Then regression + preservation must pass.
   Otherwise `rejected`.

Timeouts and pytest internal/collection errors are treated as `blocked`
(infrastructure problem), not as a passing or expected failure. See
`INFRA_EXIT_CODES` at `validation/verify.py:16`.

Important: the "patched" phase applies the corrective diff to the buggy
snapshot, so it proves the reference diff really repairs the tested state, not
merely that the original code is good.

### 7.3 What counts as a correct buggy failure

`validation/pytest_log.py` parses the console log:

- `parse()` extracts counts, per-node outcomes, the pytest exit code from Nox's
  failure line (or 0 on Nox success), and whether the Nox session succeeded.
- `all_passed()` requires exit 0, no failures/errors/skips, every requested
  node `PASSED`, and `passed` count equal to the number of node IDs.
- `failed_as_expected()` (`validation/pytest_log.py:58`) requires:
  - pytest exit code exactly 1,
  - no collection errors,
  - every regression node `FAILED`,
  - the candidate-specific `expected_failure` regex matches somewhere in the
    log.

This is why each candidate has a concrete regex such as
`assert 1000000 == 1048576` rather than a generic `AssertionError`. It proves
the failure is the intended behavioral break, not an unrelated crash.

### 7.4 Sandbox

`validation/sandbox.py:24` builds the `bwrap` command:

- host `/` mounted read-only;
- disposable workspace bind-mounted **at the reference checkout path**, so the
  existing Nox venv's absolute paths resolve;
- `salt/.nox` mounted read-only so Nox reuses it without writing;
- `--unshare-all` (no network), `--clearenv`, throwaway HOME, real unprivileged
  uid;
- `SKIP_REQUIREMENTS_INSTALL=1` so Nox never calls pip;
- `prlimit` CPU 600 s, address space 8 GiB, file size 512 MiB, and a 600 s
  wall-clock timeout.

The test argv is exactly:

```
python3 -m nox -e "test-3(coverage=False)" -- <node ids>
```

The same Nox session the user validated is reused; no packages are installed
and no network is available.

---

## 8. Stage 5: record construction

After verification succeeds, `build_one` builds the record in
`generator/build.py:183`:

- `repository_before.files[0]` is a **bounded excerpt** of the buggy file,
  produced by `excerpt()` (`generator/mutate.py:123`): the target symbol plus
  `context_symbols`, padded by `EXCERPT_PADDING = 2` lines. It records
  `start_line`, `end_line`, `total_lines`, and `full_file_sha256`, so the
  excerpt can be audited against the full buggy file.
- `pull_request` contains the synthetic title/description and the generated
  `fix_diff` (buggy -> fixed).
- `verification` contains the five boolean checks, the node IDs, the expected
  failure regex, the six run records (command, exit codes, counts, duration,
  log path), patch-apply records, evidence paths, and the hidden-test path.
- `quality` is `{"review_status": "unreviewed", "leakage_checked": true}`.
- `provenance` carries repo, SHA, tag, file, symbol, license, generator
  version, seed, family, candidate ID, mutation type/selection, template
  version, and generation agent/model.

The hidden test is copied to `data/hidden_tests/<record-id>/`, separately from
the model input. The raw buggy/fixed patches and all logs stay under
`data/evidence/<record-id>/`.

Before writing, `validate_example()` (`generator/schema.py:88`) enforces:

- ID format and source type;
- pinned repository and 40-hex SHA;
- safe relative `.py` source path;
- required issue fields and a non-empty repro list;
- exactly one file in `repository_before`, matching `source_file`;
- a real unified diff with `a/` and `b/` headers, a hunk header, exactly one
  file (the candidate-spec test additionally asserts one hunk);
- no invented PR number/URL/reviewers;
- status `verified` and all five checks strictly `True`;
- relative evidence log paths;
- `leakage_checked` true.

A schema failure downgrades the candidate to `rejected` rather than emitting an
invalid accepted record.

`verification.json` (written by the verifier) is the machine evidence; the
record includes paths to it and to the logs.

---

## 9. Stage 6: assembly

`python3 -m generator.build assemble` (`generator/build.py:228`) reads each
`data/evidence/<record-id>/record.json`, re-validates it against the accepted
or rejected schema, and writes:

- `data/raw/examples.jsonl`: verified records only, one JSON object per line.
- `data/rejected.jsonl`: rejected/blocked records with `rejection_reasons`.

Candidates that were never run are simply absent (no placeholder accepted
record is created).

---

## 10. Stage 7: family split, SFT export, audit

`python3 -m generator.export_sft` reads only `data/raw/examples.jsonl`, validates every
record again, then:

### 10.1 Family-level split

`generator/splits.py` assigns each **template family** to one split:

```
h = sha256(f"{seed}:{family}") % 100
h < 80 -> train
h < 90 -> validation
else   -> test
```

`update_manifest` never reassigns an existing family, and the mapping is saved
to `data/splits/manifest.json`. Every variant of a family therefore stays in
the same split. `assert_family_disjoint` enforces that no family appears in
more than one split.

In the pilot, the hash put 8 families in train, 2 in validation, and 0 in
test. The report explicitly says there is no independent test split.

### 10.2 SFT prompt

`generator/prompt.py:8` renders the user message from **only**:

- repository name,
- issue title, description, repro steps, expected/actual behavior,
- the buggy excerpt with its path and line range.

It never includes the PR text, the corrective diff, the mutation type, or the
hidden tests. `to_sft` (`generator/export_sft.py:30`) then builds:

```json
{"messages": [
  {"role": "system", "content": "..."},
  {"role": "user", "content": "<issue + buggy excerpt>"},
  {"role": "assistant", "content": "<fix diff>"}
]}
```

No model-specific chat tokens are hardcoded; the training framework applies
the student model's template.

### 10.3 Second leakage check

`leak_check_prompt` (`generator/export_sft.py:69`) asserts the rendered user prompt does
not contain:

- the PR title or description,
- the full diff,
- any added (`+`) fixed line from the diff,
- the mutation type string.

### 10.4 Training-only augmentation

`generator/augment.py` adds extra rows for **train** records only; validation
and test are never augmented. Every extra row keeps the record's verified
target diff and stays in its split.

- **Wide excerpt.** The same record with up to 30 more lines of the buggy file
  on each side of the excerpt. The buggy file is rebuilt from `work/base` plus
  the record's excerpt and checked against `full_file_sha256`. If the extra
  lines contain a line the fix adds (for example an identical line in a
  neighbouring function), the padding is reduced to 20, 10, then 5 lines; if
  none avoids it, the record gets no wide row (`wide_excerpt_skipped`).
- **Issue variants.** Alternative issue texts from
  `data/augmentation/issue_variants.json` (`{record_id: [issue, ...]}`). Each
  must pass the leakage check and the issue lint, and differ from the original;
  a bad variant fails the export. The file does not exist yet, so no issue
  variants are produced.

The rows go to `data/sft/train_augmented.jsonl` (the train records first, then
their variants). `data/sft/train.jsonl` is unchanged. Every augmented row also
goes through the prompt leakage check in 10.3.

### 10.5 Outputs

- `data/splits/<split>.jsonl`: rich family-split records.
- `data/sft/<split>.jsonl`: chat-format records.
- `data/sft/train_augmented.jsonl`: train records plus augmented rows.
- `data/evaluation_manifest.jsonl`: per-record hidden test path/install path,
  bug patch, reference fix patch, regression/preservation node IDs, expected
  failure regex, test command, and patch/test instructions.
- `data/splits/audit.json`: family counts, disjointness, cross-split
  near-duplicate audit (prompt and diff via `difflib` ratio >= 0.85, plus
  same-symbol checks), and prompt leakage findings.

The evaluation manifest is intentionally separate from the SFT files; hidden
tests and reference patches must never enter the model input.

---

## 11. Worked example: C01 (`is_true`)

This is the real pilot record `salt-synthetic-000001`.

1. **Candidate** (`generator/candidates.py:23`):
   - family `salt.utils.data::is_true`, file `salt/utils/data.py`, symbol
     `is_true`, type `boundary_condition`.
   - mutation: `find = "        return value > 0\n"`,
     `replace = "        return value >= 0\n"`.
2. **Buggy behavior:** `is_true(0)` returns `True` because the comparison now
   accepts zero. Expected-failure regex targets
   `where True = <function is_true at 0x...>(0)`.
3. **Hidden tests:** regression checks `0, "0", 0.0, "0.0"` are false;
   preservation checks positive numbers, negative numbers, strings, `None`,
   lists, and dicts.
4. **Verification:**
   - original regression PASS, preservation PASS;
   - buggy regression FAIL (`assert True is False`), preservation PASS;
   - `fix.patch` applies and restores the file byte-for-byte;
   - patched regression PASS, preservation PASS.
5. **Record:**
   - excerpt lines 1165-1193 of 1708 from the buggy file;
   - `bug.patch` (original -> buggy) and `fix.patch` (buggy -> original) under
     `data/evidence/salt-synthetic-000001/`;
   - issue and PR text as authored in the candidate, no fix leaked.
6. **Export:** family `salt.utils.data::is_true` hashes to `train`, so both
   `data/splits/train.jsonl` and `data/sft/train.jsonl` contain it.

The SFT assistant target for C01 is the corrective diff (one changed line,
with context):

```
--- a/salt/utils/data.py
+++ b/salt/utils/data.py
@@ -1185,7 +1185,7 @@

     # Now check for truthiness
     if isinstance(value, ((int,), float)):
-        return value >= 0
+        return value > 0
     if isinstance(value, str):
         return str(value).lower() == "true"
     return bool(value)
```

---

## 12. Tests for the pipeline itself

`tests/test_pipeline.py` (stdlib `unittest`, no Salt execution except one
candidate-spec test) covers:

- mutation application, occurrence selection, rejection of formatting-only,
  comment-only, syntax-error, and out-of-symbol edits; multi-line mutations
  within `max_changed_lines` and rejection of larger ones;
  method and class symbols;
- augmentation: rebuilding the buggy file, wide excerpts, avoiding fixed lines
  from neighbouring code, issue-variant checks;
- diff round-trip through real `git apply`;
- excerpt bounds;
- leakage checker behavior;
- strict schema accept/reject cases;
- pytest log parsing for pass, expected fail, collection error, unknown exit;
- deterministic splitting, ~80/10/10 ratio over many families, no family
  reassignment, variants staying together, near-duplicate detection;
- verifier orchestration with a fake runner: verified path, regression not
  failing, preservation failing, original failing, timeout/blocked, invalid
  mutation;
- SFT shape and no PR leakage;
- every candidate spec (when `work/base` exists): valid mutation within its
  line limit, one hunk, no leakage, named tests present, test file compiles.

Run with:

```bash
python3 -m unittest discover -s tests -t . -v
```

This test suite validates the machinery; it does not prove the generated
examples' behavioral quality beyond the hidden tests that were authored.

---

## 13. Reality check: what is and is not automated

Automated:
- pinned-revision checks, snapshotting;
- mutation validity and diff generation;
- sandboxed three-state test execution and log parsing;
- patch application and byte-for-byte restoration;
- schema validation, record assembly, family splitting, SFT export, leakage and
  near-duplicate audits.

Not automated:
- selecting which functions to target;
- writing the mutation (`find`/`replace`);
- writing hidden regression/preservation tests;
- writing issue and PR text;
- human review of issue quality.

Issue/PR text was drafted by the
coding agent (`claude-code 2.1.330`, `claude-opus-5-5`), not by Ollama, because
the Ollama server was not running. Mutation sites are also agent-chosen.

---

## 14. Known limitations of the pilot

- In the pilot: one mutation per family, and no family landed in `test`, so
  there was no independent test split. (The current set has 54 families with
  several mutations and a 40-record test split.)
- Hidden tests are authored locally; upstream Salt test modules were not run
  against the buggy variants.
- Leakage checks are verbatim/heuristic and cannot catch paraphrased hints.
- `review_status` was `unreviewed` at pilot time; the current 100-record set is
  reviewed (`quality.review` in each record).
- Assistant-only loss masking and chat-template behavior are training-side
  concerns and were not verified here.
- The sandbox is bubblewrap namespaces, not a VM or full container image.
- A retry after changing the expected-failure regexes is documented in the
  report; the matchers were finalized after inspecting attempt-1 logs, though
  each encodes a wrong value predicted by the issue text.
- Generation is not seeded at the mutation-selection level; only split
  assignment and record seeds are deterministic.

---

## 15. Adding a candidate

1. Pick a deterministic, side-effect-free function or method in a file under
   the per-file cap.
2. Add a spec to a new `generator/candidate_batches/bNN.py` (next number,
   10 specs per module) with:
   one `find`/`replace` inside `symbol`, a specific `expected_failure` regex,
   regression tests that fail only because of the mutation, preservation tests
   that pass in all three states, an issue text that describes observable
   behavior without the fix, and a PR title/description.
3. Run the pipeline:

```bash
python3 -m unittest discover -s tests -t . -v
python3 -m generator.build preflight
python3 -m generator.build run --only C301
python3 -m generator.build assemble
python3 -m generator.export_sft
```

If any check fails, inspect `data/evidence/<record-id>/` and the rejected
record; fix the candidate, not the verification standard.

---

## 16. Quick file reference

| Path | Role |
|---|---|
| `generator/config.py` | Pinned tag/SHA, paths, seed, sandbox limits, license, generation metadata. |
| `generator/candidates.py` | All candidate specs (mutation + tests + issue/PR text). |
| `generator/mutate.py` | Symbol span, mutation validation, unified diff, excerpt. |
| `generator/build.py` | `preflight`, `run`, `assemble`; record construction. |
| `generator/schema.py` | Strict accepted/rejected record validation. |
| `generator/leakage.py` | Pre-execution issue leakage heuristic. |
| `generator/splits.py` | Family-level deterministic split + near-duplicate audit. |
| `generator/prompt.py` | Render the model-facing user prompt. |
| `validation/verify.py` | Three-phase verification state machine and patch application. |
| `validation/sandbox.py` | bubblewrap/prlimit/Nox execution. |
| `validation/pytest_log.py` | Parse pytest/Nox output and apply pass/fail rules. |
| `generator/export_sft.py` | Splits, SFT JSONL, evaluation manifest, prompt leakage audit. |
| `tests/test_pipeline.py` | Tests for all of the above machinery. |
| `data/raw/examples.jsonl` | Verified records only. |
| `data/rejected.jsonl` | Rejected/blocked records with reasons. |
| `data/evidence/<id>/` | Per-candidate logs, patches, `record.json`, `verification.json`. |
| `data/hidden_tests/<id>/` | Hidden tests, kept out of model input. |
| `data/splits/`, `data/sft/` | Family-split records and chat-format exports. |
| `data/evaluation_manifest.jsonl` | Evaluation instructions and hidden test references. |

---

## Annex A — The source-family model

This annex explains the `family` / `template_family` field that appears in candidate
specs, provenance, the split manifest, and the expansion plan. It is the single most
important concept for leakage-safe splitting, and the field name is easy to misread.

### A.1 One-sentence definition

A **family** is the original source symbol an example was derived from: the pinned commit,
the relative source file, and the top-level function. It is the **unit of splitting**.
Every controlled mutation of that symbol is a *variant*, and all variants of a family must
stay in the same train/validation/test split.

The name `template_family` is historical. It does **not** mean a mutation template or a
group of similar-looking functions. In this project it means **source family**.

### A.2 The hierarchy

```
source file                      salt/utils/versions.py
   └── symbol (family)           salt.utils.versions::version_cmp
         ├── variant / record    000011  (<= instead of <)
         └── variant / record    000012  (epoch index [0] instead of [-1])

another family in the same file  salt.utils.versions::compare
         ├── variant / record    000013  (!= inverted)
         └── variant / record    000014  (final membership inverted)
```

| Term | Meaning | Example |
|---|---|---|
| **Family** | The original symbol; the split key | `salt.utils.versions::version_cmp` |
| **Variant** | One controlled mutation of that symbol | `<=` instead of `<` |
| **Record** | One JSON example for a variant | `salt-synthetic-000011` |
| **Source file** | Where the symbol lives; can host several families | `salt/utils/versions.py` |

A source file can contain multiple families. A family is always exactly one symbol. A
family can contain one or many variants. The per-file cap (`MAX_PER_SOURCE_FILE`) is
orthogonal: it limits examples per file, not families per file. The cap was 4 for the
50-record milestone and is now 5.

### A.3 Why the family, not the row, is the split unit

Suppose family `salt.utils.data::is_true` has three variants:

- **A:** buggy `>= 0` instead of `> 0` (zero accepted);
- **B:** the integer/float check removed (strings affected);
- **C:** comparison against `1` instead of `0`.

They have different issues, buggy snapshots, hidden tests, and diffs. But the *repair* is
the same function. If A is in train and C is in test, a model can memorise the correct
`is_true` from A and appear to solve C. The test score then measures recall, not
bug-fixing.

```
WRONG                                  RIGHT
train: is_true variant A               train: is_true A, B, C
test:  is_true variant C               test:  list_diff variant A
       (same fix seen in training)            (unseen family)
```

The rule from the generation prompt follows: identify the family first, assign it to a
split, and only then generate mutations. Evaluation uses **different symbols**, not
different mutations of the same symbol.

### A.4 What counts as the same family

Same family:

- every mutation of the same top-level function in the same file;
- variants generated at different times, by different agents, with different mutation
  types;
- decorators or wrappers around the function do not create a new family; the symbol is
  the function.

Different family:

- a different function, even in the same file;
- the same function name in a different file or module;
- a helper that appears only as `context_symbols` in the excerpt. Context is shown to the
  model but is not the family key. For example, `is_quoted` is the family; `dequote` is
  included in the excerpt for context but is not its own family.

Judgement call: two *different* functions can be near-duplicates — copied helpers, or the
same algorithm under different names. The hash cannot know that. The rule is: if they
share substantially the same implementation or behavioural contract, merge them into one
family **before** splitting. If they merely share an idiom but have different contracts,
keep them separate. The pilot kept `is_true` and `to_num` separate: both convert
int/float, but their contracts differ. The cross-split near-duplicate audit
(`difflib` ratio ≥ 0.85 plus same-symbol checks) is the backstop, but it reports rather
than merges; merging is a manual decision.

### A.5 How the identity is written

In a candidate spec (`generator/candidates.py`):

```python
"cid": "C11",
"family": "salt.utils.versions::version_cmp",
"source_file": "salt/utils/versions.py",
"symbol": "version_cmp",
```

In a record's provenance:

```json
"source_file": "salt/utils/versions.py",
"symbol": "version_cmp",
"source_symbol": "salt/utils/versions.py::version_cmp",
"template_family": "salt.utils.versions::version_cmp"
```

Two formats identify the same thing:

- `source_symbol` uses the **path** form (`salt/utils/versions.py::version_cmp`) for
  traceability;
- `template_family` uses the **dotted module** form
  (`salt.utils.versions::version_cmp`) as the split key.

The inconsistency is worth standardising eventually. The operational rule is that the
family string is **stable**: it feeds the split hash, so renaming a family changes its
split. Never rename one after it has been assigned.

### A.6 The lifecycle

1. **Choose the symbol** and give it a stable family ID.
2. **Assign the family to a split before authoring variants.** `assign_split` uses
   `sha256(f"{seed}:{family}") % 100`: below 80 → train, 80–89 → validation, 90+ → test.
   Families listed in `config.RESERVED_TEST_FAMILIES` are forced to test regardless of
   the hash.
3. **Persist the mapping** in `data/splits/manifest.json`. The manifest also records the
   reserved families.
4. **Never reassign an existing family.** `update_manifest` only assigns families it has
   not seen before.
5. **All variants inherit the family's split automatically**, including variants added
   later.
6. **Assert disjointness.** `assert_family_disjoint` fails if one family appears in more
   than one split.
7. **Audit near-duplicates across families** after export. If related families landed in
   different splits, merge them and correct the split manually; the audit does not
   rewrite the manifest.

The manifest is the memory. Re-running export with the same seed and manifest keeps every
family where it was.

### A.7 Current state (2026-12-03)

- **300 records, 228 families** (C01–C300), 151 source files.
- **54 families have two or more variants.** Three families group several related symbols
  (`GROUPED_FAMILIES` in `generator/config.py`): `salt.utils.msgpack::kwargs_sanitizing_wrappers`
  (train), `salt.utils.yamldumper+json::dump_wrappers` (test) and
  `salt.utils.kickstart::line_parsers` (train, 3 records).
- **Splits:** train 177 families / 222 examples, validation 23 / 38, test 28 / 40. The 16 test
  families of the 100-record release are unchanged; new families were assigned by the hash.
- **File concentration:** the cap is 5; eighteen files are at 5 and none exceeds it.
- **Cross-family exposure:** a record's excerpt must not contain the fixed line of another
  family's record. Nine such exposures exist from the first 100 records, all within one split;
  none were added in C101–C300.
- Split changes made after assignment are logged in `data/splits/manifest.json`
  under `corrections`.

### A.8 What a family is not

- Not a group of similar mutation types ("all boundary bugs").
- Not a source file.
- Not a hidden-test file.
- Not a folder or a generation batch.
- Not a claim that the code is identical — it is a claim that the repair would be the
  same or near-identical, so variants cannot be split across evaluation boundaries.

### A.9 Adding a family: practical checklist

1. Pick a deterministic, side-effect-free function or method.
2. Write the family ID as `<dotted.module>::<symbol>`.
3. Check that the symbol is not already covered under another family name.
4. Add the first candidate spec; let `update_manifest` assign the split.
5. Add further variants with the **same** `family` string.
6. Run `python3 -m generator.export_sft`; confirm the family appears in exactly one split, the
   per-file cap is respected, and the near-duplicate audit is clean.
7. Keep a manual note if two families are conceptually close.

### A.10 Limitations of the family model

- **Top-level functions and methods of top-level classes only.** `symbol_span`
  accepts `name` (a top-level function or class) or `Class.method`; nested
  functions and methods of nested classes are not supported.
- **The family ID does not include the commit SHA.** The dataset is pinned to one
  revision, so this is acceptable, but a regeneration against a different revision should
  be treated as a new dataset or the family ID extended.
- **Conceptual near-duplicates need a human.** The hash and audit cannot decide that two
  differently named helpers implement the same contract.
- **`template_family` is a misleading name.** It is retained for schema compatibility;
  read it as "source family".

