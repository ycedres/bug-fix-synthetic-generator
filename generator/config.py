"""Static configuration: paths, pinned revision, metadata.

Everything here is about *this* machine/run; nothing is guessed. Values that
could not be determined are left as ``None`` rather than invented.
"""

import os
import pathlib

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent

# Read-only reference checkout (never written to by this project).
# Defaults to ./salt; set the SALT_REF environment variable to use a checkout
# elsewhere (it must still be v3006.30 at EXPECTED_SHA with its Nox venv).
SALT_REF = pathlib.Path(os.environ.get("SALT_REF", PROJECT_ROOT / "salt")).resolve()
EXPECTED_TAG = "v3006.30"
EXPECTED_SHA = "b037a58a115e56369f05c81ca9f5acb65eaf984a"
UPSTREAM_REPOSITORY = "https://github.com/saltstack/salt"

# Nox-managed environment created by the user's verified smoke-test run.
NOX_DIR = SALT_REF / ".nox"
NOX_SESSION = "test-3(coverage=False)"
NOX_VENV = NOX_DIR / "test-parametrized-3-crypto-none-transport-zeromq-coverage-false"

# Disposable working area (outside the reference checkout).
WORK_DIR = PROJECT_ROOT / "work"
BASE_SNAPSHOT = WORK_DIR / "base"

DATA_DIR = PROJECT_ROOT / "data"
EVIDENCE_DIR = DATA_DIR / "evidence"
HIDDEN_TESTS_DIR = DATA_DIR / "hidden_tests"
RAW_EXAMPLES = DATA_DIR / "raw" / "examples.jsonl"
REJECTED = DATA_DIR / "rejected.jsonl"
SPLITS_DIR = DATA_DIR / "splits"
SPLIT_MANIFEST = SPLITS_DIR / "manifest.json"
SFT_DIR = DATA_DIR / "sft"
EVAL_MANIFEST = DATA_DIR / "evaluation_manifest.jsonl"
# Training-only augmentation (generator/augment.py).
ISSUE_VARIANTS = DATA_DIR / "augmentation" / "issue_variants.json"
SFT_TRAIN_AUGMENTED = SFT_DIR / "train_augmented.jsonl"

GLOBAL_SEED = 20261122

# Expansion policy: complete families reserved for the test split before
# authoring. Applied to new families only; existing assignments never change.
RESERVED_TEST_FAMILIES = (
    "salt.utils.listdiffer::list_diff",
    "salt.utils.platform::spawning_platform",
    "salt.utils.dateutils::total_seconds",
    # checkpoint 1, batch 1
    "salt.utils.yamldumper::get_dumper",
    "salt.utils.path::sanitize_win_path",
    "salt.utils.dictupdate::update",
    "salt.utils.dateutils::date_cast",
    "salt.utils.itertools::fnmatch_multiple",
    # 70 -> 100 pass
    "salt.utils.gzip_util::compress",
    "salt.utils.gzip_util::uncompress",
    "salt.utils.json::loads",
    # post-checkpoint correction (2026-12-02): yamldumper::dump, yamldumper::safe_dump
    # and json::dumps share one contract and are grouped as one family. The
    # msgpack::pack/unpack/unpackb reservations are withdrawn: those functions
    # are grouped with msgpack::packb (train). See data/splits/manifest.json.
    "salt.utils.yamldumper+json::dump_wrappers",
)

# Families that group several related symbols: distinct functions that share
# substantially the same behavioral contract belong to one family (AGENTS.md). Informational; the grouping itself lives in each spec's "family".
GROUPED_FAMILIES = {
    "salt.utils.msgpack::kwargs_sanitizing_wrappers": (
        "salt/utils/msgpack.py::pack",
        "salt/utils/msgpack.py::packb",
        "salt/utils/msgpack.py::unpack",
        "salt/utils/msgpack.py::unpackb",
    ),
    "salt.utils.yamldumper+json::dump_wrappers": (
        "salt/utils/yamldumper.py::dump",
        "salt/utils/yamldumper.py::safe_dump",
        "salt/utils/json.py::dumps",
    ),
    # The kickstart parse_* helpers are one argparse boilerplate per command;
    # their prompts are near-identical, so they form one family (2026-12-03).
    "salt.utils.kickstart::line_parsers": (
        "salt/utils/kickstart.py::clean_args",
        "salt/utils/kickstart.py::parse_*",
    ),
}

# Hard cap on accepted examples derived from one source file.
# Raised from 4 to 5 for the 70 -> 100 pass (checkpoint 1, batches 3-5).
MAX_PER_SOURCE_FILE = 5

# Licensing, verified from LICENSE + NOTICE at the pinned commit; the selected
# files carry no per-file license header and are not vendored (salt/ext).
SOURCE_LICENSE = (
    "Apache-2.0 (repository LICENSE at pinned commit; NOTICE: "
    "Copyright 2012-2022 VMware, Inc.; no per-file header in source file)"
)

# Generation metadata. The issue/PR texts in generator/candidates.py were
# drafted by the coding agent running this task. Ollama was found installed
# but its server was not running, so it was NOT used.
GENERATION_AGENT = "claude-code 2.1.330"
GENERATION_MODEL = "claude-opus-5-5"
ISSUE_TEMPLATE_VERSION = "issue-template-v2"

SFT_SYSTEM_PROMPT = (
    "You are a Python developer. Return only a valid unified diff that fixes "
    "the reported bug with minimal unrelated changes."
)

# Sandbox resource limits.
SANDBOX_WALL_TIMEOUT = 600  # seconds
SANDBOX_CPU_SECONDS = 600
SANDBOX_ADDRESS_SPACE = 8 * 1024**3  # bytes
SANDBOX_FILE_SIZE = 512 * 1024**2  # bytes

# Excerpt padding (lines before/after the target symbol(s)).
EXCERPT_PADDING = 2
