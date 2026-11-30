"""Replace machine-specific absolute paths with neutral placeholders.

Evidence (logs, verification.json, records) is committed, so it must not
reveal where the checkout or project lives on the machine that produced it.
Paths are rewritten, longest first, to:

    $SALT_REF       the Salt checkout (also the in-sandbox repo root)
    $PROJECT_ROOT   this project
    ~               the user's home directory (fallback)

Relative paths such as ``salt/utils/json.py`` are left untouched, so
expected-failure matchers and log parsing are unaffected.
"""

import os
import pathlib

from generator import config


def _replacements():
    pairs = [
        (str(config.SALT_REF), "$SALT_REF"),
        (str(config.PROJECT_ROOT), "$PROJECT_ROOT"),
        (str(pathlib.Path.home()), "~"),
    ]
    # Resolved and unresolved spellings can differ (symlinks); cover both.
    for raw, placeholder in list(pairs):
        real = os.path.realpath(raw)
        if real != raw:
            pairs.append((real, placeholder))
    return sorted({p for p in pairs if p[0] not in ("", "/")}, key=lambda p: -len(p[0]))


def redact(value):
    """Redact a string, or recursively the strings in a list/tuple/dict."""
    if isinstance(value, str):
        for old, new in _replacements():
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, tuple):
        return tuple(redact(v) for v in value)
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    return value
