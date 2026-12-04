"""Candidate specs added after checkpoint 1, one module per batch of 10.

Each module defines ``CANDIDATES`` (same spec format as generator/candidates.py).
Order matters: a candidate's record id comes from its position in the combined
list, so batches are appended in order and never reordered.
"""

import importlib
import pkgutil

HDR = '"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""\n'


def load_batches():
    names = sorted(m.name for m in pkgutil.iter_modules(__path__) if m.name.startswith("b"))
    out = []
    for name in names:
        out.extend(importlib.import_module(f"{__name__}.{name}").CANDIDATES)
    return out
