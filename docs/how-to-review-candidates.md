# How to review candidates

Companion to `docs/how-generation-works.md`. That document explains how records are
generated and proven by execution. This one is the full manual for the step that follows:
the reviewer's decision that a *verified* record is also **truthful, non-leaky, adequately
tested, and worth training on**.

Sections 1–9 describe the process; the sign-off checklist and limitations follow. The
examples cite pilot candidates (C01–C10) by ID; their records are in `data/evidence/`.

---

## 0. Short version

Verification proves that a buggy variant fails a hidden test for the intended reason and
that the reference diff repairs it. Review asks the questions a test cannot:

1. Is the issue text factually true against the code the model is shown?
2. Does it describe symptoms rather than the repair?
3. Do the hidden tests actually pin the contract?
4. Is the evidence internally consistent?
5. Is this example too easy, too narrow, or otherwise misleading?

Every record starts as `"review_status": "unreviewed"`. Review is the only step that may
change it to `"reviewed"`, and it must never edit a verification boolean by hand.

All 100 current records are `reviewed`. The pilot pass (2026-11-30) reviewed 10 and
rejected none; four were reworded or re-tested and re-verified before approval.

---

## 1. Why review exists

A record can be perfectly "verified" and still be bad training data. The failure modes are
different from generation failures:

| Failure class | Example | Why verification misses it |
|---|---|---|
| **False issue** | The report cites documentation that does not exist in the excerpt | Tests prove behaviour, not prose |
| **Leaky issue** | The description states the repair condition | The automated check only catches verbatim diff/assert lines |
| **Under-tested issue** | One symptom is pinned, another observable symptom is not | The tests pass; the bug report is incomplete |
| **Misleading difficulty** | The docstring above the buggy line states the contract | The record is valid but teaches almost nothing |
| **Unrealistic report** | Overbroad claim ("anything else raises") not demonstrated by the repro | Tests only cover the demonstrated case |
| **Wrong provenance** | Family groups variants of different symbols; seed/tag/SHA wrong | Schema checks structure, not meaning |

Review is therefore a **semantic audit**, not a second test run. It reads the model input
as the student will see it, checks the claims against the code, and decides whether the
record should enter the training or evaluation set.

A useful rule of thumb: if the reviewer learns the fix from the *issue text alone* without
reading the code, the issue leaks. If the reviewer learns it immediately from the
*docstring that is necessarily in the excerpt*, that is a difficulty note, not a leak —
but it should be recorded and considered for evaluation.

---

## 2. Where review sits

```
author candidate
      |
      v
leakage pre-check (issue vs diff/tests)
      |
      v
6 sandboxed runs + patch round-trip
      |
      v
record.json  (review_status = "unreviewed")
      |
      v
+---------------------------------------------------------------+
|                        MANUAL REVIEW                          |
|  inspect prompt -> fact-check -> leakage -> tests -> evidence |
+---------------------------------------------------------------+
      |
      +----------------+-------------------+------------------+
      |                |                   |                  |
   approve         approve+note          reword             exclude/reject
      |                |                   |                  |
      |                |          edit candidates.py,          |
      |                |          re-run that candidate,       |
      |                |          review the new record       |
      |                |                   |                  |
      +----------------+-------------------+                  |
                       |                                      |
                       v                                      v
              quality.review block                  data/rejected.jsonl
                       |
                       v
          assemble -> export_sft -> splits
```

Important: the pipeline's **source of truth is `data/evidence/<id>/record.json`**.
`data/raw/examples.jsonl` is a derived artifact rebuilt by `generator.build assemble`.
Editing the JSONL directly is overwritten. Editing `record.json` survives assembly but is
overwritten if the candidate is re-run. Therefore:

- **issue text changes** go into `generator/candidates.py` and require a re-run;
- **test changes** go into the spec's `test_source` and require a re-run;
- **review metadata** may be added to `record.json` (or a durable sidecar) and survives
  assembly, but not a re-run.

After any re-run, the new record is `unreviewed` again. Re-approve it.

Review happens per batch, before the next batch is generated: a defect in a template or
generator rule repeats in every later record, so it is cheapest to catch after ten.

---

## 3. Inputs and artifacts

| Artifact | Path | What it contains | Review use |
|---|---|---|---|
| Candidate spec | `generator/candidates.py` | family, symbol, mutation, tests, issue, PR | Edit here when rewording |
| Rendered prompt | `generator/prompt.py` output / `data/sft/<split>.jsonl` | exactly what the student sees | **Read this first** |
| Record | `data/evidence/<id>/record.json` | issue, excerpt, diff, verification, quality | The review object |
| Hidden tests | `data/hidden_tests/<id>/` | regression + preservation tests | Check contract coverage |
| Verification | `data/evidence/<id>/verification.json` | six runs, parsed results, patch records | Spot-check machine claims |
| Logs | `data/evidence/<id>/*.log` | raw pytest/Nox output | Confirm the failure reason |
| Patches | `data/evidence/<id>/bug.patch`, `fix.patch` | original→buggy, buggy→fixed | Confirm minimality and round-trip |
| Environment | `data/evidence/environment.json` | host/tool/interpreter facts | Provenance audit |
| Split manifest | `data/splits/manifest.json` | family→split mapping, reservations | Family leakage audit |
| Audit | `data/splits/audit.json` | counts, leakage, near-duplicates, coverage | Cross-record audit |

The PR title and description are **not** in the model prompt, but they are part of the
synthetic record and may appear in reports. They are reviewed too.

The prompt renders only: repository name, issue title, description, reproduction steps,
expected/actual behaviour, and the buggy excerpt. It never includes the PR text, the
corrective diff, the mutation type, or the hidden test.

To render a prompt for inspection:

```bash
python3 - <<'EOF'
import json
from generator.prompt import render_user_prompt
rows = [json.loads(l) for l in open("data/raw/examples.jsonl")]
print(render_user_prompt(rows[0]))
EOF
```

---

## 4. Preconditions

Before reviewing, confirm the context is the pinned one:

- `git -C salt describe --tags --exact-match` → `v3006.30`
- `git -C salt rev-parse HEAD` → `b037a58a115e56369f05c81ca9f5acb65eaf984a`
- `git -C salt status --short` → empty
- `python3 -m generator.build preflight` → no problems (bwrap, prlimit, Nox venv)
- `python3 -m unittest discover -s tests -t .` → pipeline tests pass

A review of records generated on a different revision is meaningless. If the tag or SHA
differs, stop and report the mismatch rather than reviewing.

Review does not require re-running the tests. If a record's issue text and tests are
unchanged, the executed evidence remains valid. If either changes, re-run the candidate.

---

## 5. The review workflow

### Step 0 — Select the record and gather its artifacts

Use the record ID (`salt-synthetic-NNNNNN`) and its spec CID (`C01`…). Read:

- the rendered prompt;
- `record.json` (`issue`, `repository_before`, `pull_request`, `verification`, `quality`);
- the hidden test file;
- the six logs, or at least the buggy regression log;
- `verification.json` for the parsed matrix.

### Step 1 — Read the prompt as the student sees it

Do not review the JSON fields and imagine the prompt; render it. Check that:

- the issue is the first thing the student reads;
- the excerpt contains the buggy line and enough context to localise it;
- the excerpt does not contain unrelated files or the hidden tests;
- no PR/diff/mutation/test text appears.

Pass: the prompt is self-contained and the task is well-posed.

### Step 2 — Reproduce the bug from the excerpt

Derive the behaviour yourself, not from the issue:

- trace the buggy line for the values in the reproduction;
- confirm `actual_behavior`;
- confirm `expected_behavior` follows from the function's purpose or documented contract
  **that is visible in the prompt**;
- check names, argument order, units, error types, and CLI/pillar context.

Pass: every claim is true against the shown code and the repro is plausible.

### Step 3 — Leakage and difficulty

Two layers:

- **Verbatim** (automated): the issue must not contain a changed diff line, a hidden
  `assert` line, the mutation-type label, or a banned phrase (`mutation`, `injected`,
  `the fix is`, `off-by-one`, …). `generator/leakage.py` enforces this before execution;
  `generator/export_sft.py` checks the rendered prompt against the PR text, the diff, fixed lines,
  and the mutation type.
- **Paraphrase** (human): the issue must not state the repair condition. Describe the
  symptom and the contract, not the edit.

Also assess **localisation difficulty**:

- Is the contract stated in a docstring/comment that is necessarily in the excerpt?
- Does a sibling branch show the missing normalisation?
- Is the regression test literally the docstring example?

These are not leaks, but they lower difficulty. Record them as notes and consider them
for the training/evaluation split policy.

Pass: no verbatim leak, no fix statement; difficulty notes recorded.

### Step 4 — Hidden-test quality

Ask:

1. Does the regression test fail on the buggy source **only** because of the intended
   behaviour?
2. Does the expected-failure regex encode the **wrong value**, not just `AssertionError`?
3. Is the regression too narrow (single literal), such that a hard-coded fix would pass?
   The model cannot see the tests, so this is a training-strength issue more than a leak.
4. Do preservation tests constrain lazy fixes (negatives, empty input, other types) and
   still pass on the buggy source?
5. Is any observable symptom of the mutation missing from both the issue and the tests?

Pass: the tests pin the contract and preservation survives the mutation.

### Step 5 — Verify the evidence matrix, don't re-run it

The verifier already enforced:

| phase | regression | preservation |
|---|---|---|
| original | pass | pass |
| buggy | fail with expected reason | pass |
| patched | pass | pass |

Confirm in the record and inspect one or two logs. Check that:

- the buggy log contains the actual wrong value named by the issue;
- the expected-failure regex matches that log and not the passing original log;
- `git apply --check` and `git apply` both exited 0;
- the patched file is byte-identical to the original (`full_file_sha256`/restore check);
- `record.diff == fix.patch`.

Pass: the machine evidence is consistent with the claims.

### Step 6 — Provenance and bounds

- base tag and 40-hex SHA match the pinned checkout;
- `source_file` is the file that contains `symbol`;
- `template_family` identifies the original symbol, so all variants stay together;
- seed, mutation type, mutation-selection method, generation agent/model are truthful;
- license/attribution is correct;
- excerpt bounds contain the changed line; `total_lines` and `full_file_sha256` match the
  buggy file;
- for multi-variant families, every variant names the same family.

Pass: the record can be traced to a specific upstream revision and symbol.

### Step 7 — Decide

Use the taxonomy in §7. Write the note while the evidence is open; do not reconstruct it
from memory later.

### Step 8 — Record and re-export

For approval, add the `quality.review` block (§9). For a reword or test change:

1. edit `generator/candidates.py`;
2. run the static checks (`python3 -m unittest discover -s tests -t .`);
3. re-run only the affected candidate(s);
4. inspect the new record and logs;
5. approve or iterate;
6. `python3 -m generator.build assemble`;
7. `python3 -m generator.export_sft`.

---

## 6. The six checks, in detail

### Check 1 — Prompt hygiene

**Question:** Does the student receive only the issue and the buggy code?

**Look at:** the rendered prompt, not the record.

**Pass:** repository name, issue, repro, expected/actual, and excerpt only.

**Common failures:** PR text pasted into the description; a fixed line included as an
"example"; hidden-test asserts quoted as a "reproduction"; mutation-type words leaking
into prose.

**Automation:** `generator/leakage.py` (pre-execution) and `generator.export_sft.leak_check_prompt`
(export-time). Both are verbatim heuristics; they do not catch paraphrase.

**Pilot example:** C14 in the expansion tripped the export check because the fixed line
`return False` also appears in another branch of the same excerpt. The fix was to choose a
different mutation, not to weaken the check. This is the correct direction: a generic line
is not evidence that the *intended* fixed line leaked, but the safest response is to
avoid the ambiguity.

### Check 2 — Factual accuracy

**Question:** Is every claim true against the visible code?

**Look at:** the reproduction values, the buggy line, the docstring in the excerpt, and the
function's callers if the issue mentions them.

**Pass:** the reviewer can reproduce `actual_behavior` and justify `expected_behavior`
from the shown context.

**Common failures:**

- citing documentation that is not in the excerpt (C02);
- overbroad scope: "anything else raises" when only strings were demonstrated (C10);
- a hedge that is unverified ("`list` is not documented") — C09 was verified true, but it
  still needed checking;
- describing a mechanism instead of a symptom ("the index is off by one").

**Pilot example:** C02 said *"Per its docs, … handle_metric=True …"*. The v3006.30
`human_to_bytes` docstring stops at `.. versionchanged:: 3005` and never mentions
`handle_metric`. The behaviour claim was right; the attribution was false.

### Check 3 — Solution disclosure

**Question:** Does the issue state the repair?

**Look at:** the issue text against the diff. Read for invariants: "must be wrapped in the
same quote at both ends" (C04) is the fix condition; "the comparison should be strict" is
the fix.

**Pass:** symptoms and contract only; the repair is not stated.

**Common failures:**

- restating the added condition;
- naming the exact operator or branch;
- quoting the fixed line;
- using the mutation-type name.

**Nuance:** a docstring that states the contract is not a *leak* if it is genuinely part of
the code context, but it is a difficulty note. The reviewer records it; the split policy
decides whether the record is suitable for evaluation.

### Check 4 — Hidden-test quality

**Question:** Do the tests prove the contract, not just the chosen literals?

**Look at:** the hidden test file and the buggy log.

**Pass:**

- regression fails on buggy with the expected wrong value;
- preservation passes on buggy and patched;
- the tests cover the observable contract, not implementation text;
- the issue and tests agree on which symptoms matter.

**Common failures:**

- a test that passes on buggy because it asserts a different symptom (C16, C17 during
  the expansion: the preservation group contained cases the mutation also broke; those
  belong in regression);
- a regression that is a single literal lifted from the docstring (C06);
- an untested second symptom (C05: the mutation also accepted too-few truthy items);
- a preservation test that is so weak it only checks "does not crash".

### Check 5 — Evidence consistency

**Question:** Do the logs and patches say what the record claims?

**Look at:** `verification.json`, the buggy regression log, `patch_apply.log`,
`fix.patch`.

**Pass:** the matrix is complete; the expected regex matches the intended wrong value;
patch application is clean and restores the file.

**Common failures:**

- a generic regex (`AssertionError`) that would match an unrelated crash;
- a matcher written after seeing the logs without checking it does not match the original
  log;
- an infra failure (timeout, collection error) misread as a behavioural failure — the
  verifier treats those as `blocked`, and review should not "fix" them by rewording.

**Pilot caveat:** the pilot's expected-failure regexes were finalised after attempt 1 saw
the logs. Each still encodes a value predicted by the issue's
"actual behavior", but the ordering is a process caveat a reviewer should know.

### Check 6 — Provenance and bounds

**Question:** Is the record traceable and correctly scoped?

**Look at:** `provenance`, `repository_before.files[0]`, the source file.

**Pass:** tag/SHA, file, symbol, family, seed, license, and excerpt hashes all agree.

**Common failures:**

- a family that groups different symbols (then variants could split across sets);
- an excerpt that omits the changed line or includes unrelated functions;
- a source file that does not contain the symbol;
- invented metadata (PR numbers, reviewers, CI results) — forbidden.

---

## 7. Decision taxonomy

| Decision | Use when | Required action |
|---|---|---|
| **approve** | Accurate, non-leaky, adequately tested, no material difficulty concern. | Add `quality.review`; keep. |
| **approve with note** | Acceptable but has a difficulty/coverage caveat (docstring contract, docstring-example test, partial symptom). | Add note; consider excluding from evaluation. |
| **reword** | Issue is false, overbroad, cites unsupported docs, or states the fix. | Edit `candidates.py`, re-run, re-review. |
| **strengthen** | Hidden test misses a symptom or preservation leaks into the mutation's blast radius. | Edit `test_source`, re-run, re-review. |
| **exclude** | Verified but unsuitable for training and evaluation. | Keep evidence; remove from export or mark eval-only. |
| **reject** | Not usable at all (broken source, non-deterministic test, unsafe execution, schema failure). | Record reasons in `data/rejected.jsonl`. |

### Two standing policies

Severity of a finding:

- **S1 critical:** leak of the fix, invalid evidence, unsafe execution, wrong provenance,
  broken patch. Do not ship; fix or reject, then re-review.
- **S2 major:** false or overbroad claim, a missing symptom that lets a wrong fix pass,
  broken preservation test, mispredicted failure. Rework, re-run, re-review.
- **S3 minor:** true and usable but improvable (single-assert test, awkward wording).
  Track it; it may ship.
- **N note:** docstring hint, docstring-example test, sibling-branch hint, partial but safe
  report, no upstream tests. Context only, not a defect.

Only S1 and S2 count as material defects. When in doubt, ask: would shipping this teach
the wrong repair, expose the answer, or make the record unverifiable? If yes, S1. If it is
false or could reward a wrong fix, S2. If it is merely easy, it is a note.

1. **Docstring-visible contracts.** If the contract is in the excerpt, the task is
   "make the code match its documentation". That is a real skill and acceptable for
   `train`, but it is a poor held-out evaluation item. Tag it (`hint_level`) and prefer
   contract-free examples for `test`.
2. **Partial bug reports.** Real reports need not enumerate every symptom. Accept a
   partial report unless the untested symptom would let a wrong fix pass. If in doubt,
   strengthen the regression test rather than expanding the prose.

### A note on "clean" counts

During this pass the request referred to "seven clean ones". There were **six** records
that needed no edit (`000001`, `000003`, `000006`, `000007`, `000008`, `000009`). C05 was
the seventh candidate outside the three reword groups, but it needed a test addition, so
it is counted as reworked, not clean. Counting candidates, decisions, and edits separately
avoids this ambiguity.

---

## 8. Defect-pattern catalogue

Collected from this pass and the expansion batch, with the concrete resolution:

| Pattern | Symptom | Example | Resolution |
|---|---|---|---|
| **Unsupported doc claim** | "Per its docs…" but the docstring is silent | C02 | Reword to the flag's intended contract |
| **Fix condition stated** | Issue repeats the added check | C04 | Reword to symptom only |
| **Overbroad scope** | "anything else" beyond the repro | C10 | Scope to demonstrated inputs |
| **Partial symptom** | Mutation has a second observable effect | C05 | Add a regression case and a sentence |
| **Docstring contradiction** | Contract sits above the buggy line | C01, C07 | Approve with note; eval policy |
| **Docstring-example test** | Regression is the docstring example | C06 | Approve with note; optional second case |
| **Sibling-branch hint** | Another branch shows the missing normalisation | C08 | Approve with note |
| **Hedge claim** | Unverified parenthetical | C09 | Verify or delete; it was true |
| **Preservation leak** | Preservation case is also broken by the mutation | C16, C17 (expansion) | Move the case to regression |
| **Wrong predicted symptom** | Issue says X, buggy log says Y | C18 (expansion) | Correct issue, test, regex; re-run |
| **Generic fixed line** | Fixed line appears elsewhere in the excerpt | C14 (expansion) | Choose a different mutation |

The first eight are review-time patterns for pilot records; the last three occurred during
authoring/verification of the expansion and are included because the same judgement
applies.

---

## 9. Recording the outcome

Approval metadata:

```json
"quality": {
  "review_status": "reviewed",
  "leakage_checked": true,
  "review": {
    "decision": "approved",
    "date": "2026-11-30",
    "reviewer": "project owner (approved in session; checklist executed by agent)",
    "agent_performed_checks": true,
    "notes": "Soft hint: the contract is visible in the adjacent docstring."
  }
}
```

`generator/schema.py` requires `review_status` to be a non-empty string and ignores extra
keys, so the `review` object is schema-safe. There is no enum enforcement; do not invent
other status strings ad hoc. If the review model grows, add an enum and a validator.

For a re-run record, also record environment-specific facts when they differ from the
pilot, for example:

```json
"verification": {
  "sandbox": {
    "proc_mount": "host-bind",
    "uid": 0,
    "note": "Re-verification host lacked CAP_SYS_ADMIN for a fresh /proc mount; /proc was exposed read-only via --ro-bind / /."
  }
}
```

What **not** to record:

- do not edit `verification.original_passed` or any other boolean;
- do not edit the diff by hand;
- do not add a review block to `data/raw/examples.jsonl` only — it is derived;
- do not claim human line-by-line review if only the agent ran the checklist.

`data/evidence/environment.json` is rewritten by `preflight`. If a review pass re-runs
candidates on a different host, that file describes the new host while the non-re-run
records keep their original run-time environment facts in `record.json`. State this
explicitly in the report; do not silently mix environments.

---

## 10. Human sign-off checklist

Use this for a sampling review. It is also the recommended template if a human reviewer
takes over the agent's checklist.

```text
Record: salt-synthetic-______   Reviewer: __________   Date: __________

[ ] Rendered prompt read as the student sees it
[ ] Issue reproduces from the excerpt; no unsupported claims
[ ] No verbatim leak (diff/assert/mutation label/banned phrase)
[ ] No paraphrased fix statement
[ ] Difficulty note recorded (docstring contract / sibling branch / docstring-example test)
[ ] Regression fails on buggy for the intended reason and expected value
[ ] Preservation passes on buggy and constrains a lazy fix
[ ] Every observable symptom is either tested or deliberately accepted as partial
[ ] Six-run matrix and patch round-trip confirmed in the evidence
[ ] Provenance, family, excerpt bounds, license truthful
[ ] Decision: approve / approve+note / reword / strengthen / exclude / reject
[ ] quality.review block written; assemble/export re-run if anything changed

Notes:
```

The agent's 2026-11-30 pass set `agent_performed_checks: true` and did not claim human
line-by-line review. Recommended human samples: `000001`, `000004`, `000006`, and the
reworded `000002` / `000010`.

---

## 11. Limitations of this review

- **No claim of human line-by-line review.** The checklist was executed by the agent under
  the owner's approval. The metadata says so.
- **Leakage detection is heuristic.** It catches verbatim leaks, not paraphrase. The
  per-record notes are the mitigation; they are judgement, not proof.
- **Hidden tests are locally authored.** They prove the chosen behaviour; upstream Salt
  tests were not run against the buggy variants during the pilot. The expansion adds
  optional upstream evidence, but not for every family.
- **No independent test split at review time.** The pilot had zero test families. The
  expansion reserved families and now has a non-empty test split, but the pilot records
  themselves remain train/validation.
- **No external benchmark.** Success on synthetic Salt tasks does not establish general
  Python bug-fixing ability.
- **Difficulty is not quantified.** "Soft hint" is a reviewer note, not a score. A future
  improvement is a `hint_level` field and a policy for which levels may enter `test`.
- **Review cannot repair a bad mutation.** If the behavioural break is trivial, unsafe, or
  not meaningful, the right action is reject/exclude, not reword the issue.

---

## Appendix A — Paths and commands

| Purpose | Path / command |
|---|---|
| Candidate specs | `generator/candidates.py` |
| Render a prompt | see §3 snippet |
| Record under review | `data/evidence/<id>/record.json` |
| Machine evidence | `data/evidence/<id>/verification.json` |
| Hidden tests | `data/hidden_tests/<id>/` |
| Approved records | `data/raw/examples.jsonl` |
| Rejected records | `data/rejected.jsonl` |
| Split manifest | `data/splits/manifest.json` |
| Split audit | `data/splits/audit.json` |
| Pipeline tests | `python3 -m unittest discover -s tests -t .` |
| Preflight | `python3 -m generator.build preflight` |
| Re-run one candidate | `python3 -m generator.build run --only C05` |
| Rebuild raw JSONL | `python3 -m generator.build assemble` |
| Rebuild splits/SFT/audit | `python3 -m generator.export_sft` |

## Appendix B — Glossary

- **Record** — one JSON object: issue, buggy excerpt, synthetic PR/diff, verification,
  provenance, quality.
- **Family** (`template_family`) — the original symbol; all mutations of it belong to one
  split.
- **Variant** — one mutation of a family.
- **Regression test** — must pass on original and patched, fail on buggy.
- **Preservation test** — must pass on all three states.
- **Expected-failure regex** — pattern that must match the buggy regression log, encoding
  the intended wrong value.
- **Fix diff** — buggy → original; the assistant target.
- **Bug patch** — original → buggy; used to reconstruct the buggy snapshot.
- **Hint level** — reviewer note for how much the excerpt gives away.
- **`review_status`** — `unreviewed` (default) or `reviewed` (after this process).
