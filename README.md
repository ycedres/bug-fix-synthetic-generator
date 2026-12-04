# Synthetic Salt bug-fix dataset generator

This tool generates **synthetic**, execution-verified issue → unified-diff
examples from a pinned `saltstack/salt` checkout. They are meant for SFT of a
small code model. None of the examples is a real GitHub issue or PR.

The task, rules, current state and how to continue generating are in
`AGENTS.md`.

Current state: **300 verified records, 228 families, 151 source files**, split
**222 train / 38 validation / 40 test** (177 / 23 / 28 families). The 27 test
records of the first 100-record release are unchanged, so earlier evaluations
remain comparable.

## Documentation

- `AGENTS.md` — task, safety rules, acceptance criteria, current state, and how
  to continue.
- `docs/how-generation-works.md` — pipeline, verification, and family model.
- `docs/how-to-review-candidates.md` — reviewing verified candidates before they
  are approved.

Reports, plans and working notes live in `working-docs/`, which is gitignored
and not part of the public repo.

## Layout

```
$SALT_REF                 read-only Salt checkout (v3006.30), outside this repo, never modified
docs/                     how generation works, how to review candidates
generator/                mutation, leakage, schema, splits, build CLI, SFT export, augmentation
generator/candidates.py   candidate specs C01-C100 (and loader for the batches below)
generator/candidate_batches/  candidate specs C101 onwards, one module per batch of 10
validation/               bwrap sandbox runner, pytest/Nox log parsing, verifier
tests/                    tests for the pipeline itself (stdlib unittest)
work/                     disposable: pristine snapshot + per-candidate workspaces
data/raw/examples.jsonl   verified records only
data/rejected.jsonl       rejected/blocked candidates with reasons
data/splits/              manifest.json, {train,validation,test}.jsonl, audit.json
data/sft/                 chat-format {train,validation,test}.jsonl, plus
                          train_augmented.jsonl (train + training-only variants)
data/evaluation_manifest.jsonl   hidden-test references (keep out of training input)
data/hidden_tests/        hidden regression/preservation tests per record
data/evidence/            logs, commands, exit codes, bug/fix patches, environment
working-docs/             local-only reports and working notes (gitignored)
```

## Requirements

- Python 3.13 with the standard library only. Nox must be importable by
  `python3` (`python3 -m nox`).
- `bwrap` (bubblewrap) and `prlimit` for the sandbox, and `git` for
  `git archive` / `git apply`.
- A local `saltstack/salt` checkout at tag `v3006.30`
  (`b037a58a115e56369f05c81ca9f5acb65eaf984a`) with a clean working tree.
- An existing Nox venv in that checkout's `.nox/`, created by running the
  smoke-test command below once from the checkout root. The pipeline **never
  installs packages**: it sets `SKIP_REQUIREMENTS_INSTALL=1` and has no network
  inside the sandbox.

## Configure: set `SALT_REF` first

**Set the `SALT_REF` environment variable before running the generator.** It
must point to the Salt checkout described above:

```bash
export SALT_REF=/path/to/salt   # your v3006.30 checkout
```

`python3 -m generator.build preflight` checks the tag, the SHA, a clean tree and
the Nox venv at `$SALT_REF`, and stops if any of them is wrong. (If `SALT_REF`
is unset, the code falls back to `./salt` inside this repo, which is gitignored
and normally absent; set the variable rather than relying on that.)

Committed evidence never contains machine-specific paths: logs, commands and
`verification.json` are written with `$SALT_REF`, `$PROJECT_ROOT` and `~` in
place of absolute paths (`generator/redact.py`).

## Reproduce

All commands run from this directory, with `SALT_REF` set.

```bash
# 0. Verified Nox smoke test (the user's command, run from the Salt root):
#    python3 -m nox -e "test-3(coverage=False)" -- tests/pytests/unit/cli/test_batch.py

# 1. Test the pipeline itself (no Salt code executed)
python3 -m unittest discover -s tests -t . -v

# 2. Preflight: checks tag v3006.30 + SHA, clean tree, sandbox, venv;
#    creates work/base via `git archive HEAD` if missing
python3 -m generator.build preflight

# 3. Re-verify individual candidates as needed (records are already assembled)
python3 -m generator.build run --only C291

# 4. Collect per-candidate records into JSONL
python3 -m generator.build assemble

# 5. Family-level split, SFT export, evaluation manifest, leakage audit
#    (slow: the near-duplicate audit compares every cross-split pair)
python3 -m generator.export_sft
```

For training, use `data/sft/train_augmented.jsonl` or `data/sft/train.jsonl`.
The augmented file has each train record twice: as is, and with a wider
excerpt of the buggy file (up to 30 extra lines on each side), so the model
has to find the bug in more code. Wider excerpts never contain a line the fix
adds. Validation and test are never augmented. See
`docs/how-generation-works.md` section 10.4.

Each verification step runs inside bubblewrap:

```
python3 -m nox -e "test-3(coverage=False)" -- tests/pytests/unit/utils/test_synthetic_cNN.py::<test>
```

The sandbox works like this:

- The network is unshared and the host filesystem is read-only.
- A disposable copy of the snapshot is mounted at the reference path, so the
  existing venv resolves. The real checkout is never written.
- `.nox` is mounted read-only.
- The environment is cleared, and the run uses the real unprivileged uid.
- prlimit caps CPU, memory, and file size, and there is a wall-clock timeout.

See `validation/sandbox.py`.

## Agent-neutral use

Any agent or person with shell access can run the steps above. Model-drafted
text lives only in the candidate specs (`generator/candidates.py` and
`generator/candidate_batches/`), in the `issue` and `pr` fields. To add
candidates:

1. Add a spec in a new `generator/candidate_batches/bNN.py`. Give it a single
   `find`/`replace` mutation inside `symbol` (a function, or `Class.method`),
   hidden tests, and a specific `expected_failure` regex. A mutation may change
   up to 4 contiguous lines if the spec sets `max_changed_lines`.
2. Re-run steps 1–5.

Verification status comes **only** from executed tests and `git apply`, never
from model claims. Records that fail any check go to `data/rejected.jsonl`
with their reasons.

## Evaluating a model on held-out records

For each line of `data/evaluation_manifest.jsonl`:

1. `git archive` the `base_commit`, then `git apply` the `bug_patch`.
2. Copy `hidden_test_file` to `hidden_test_install_path`.
3. Apply the model's diff.
4. Run the listed regression and preservation node IDs with the Nox command
   in the sandbox.

Do not give hidden tests, PR text, or reference patches to the model.

## Licensing

The source excerpts come from Salt, which is Apache-2.0 (Copyright 2012-2022
VMware, Inc.). The license text and notice are included in this repository at
`licenses/SALT-LICENSE` and `licenses/SALT-NOTICE`. Each record carries
attribution in `provenance.source_license`.
