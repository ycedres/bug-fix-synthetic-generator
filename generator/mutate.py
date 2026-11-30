"""Single controlled semantic mutation, excerpting, and diff generation."""

import ast
import difflib


class MutationError(ValueError):
    """Raised when a mutation spec is invalid or not a single semantic change."""


def symbol_span(source, symbol):
    """Return (start_line, end_line), 1-based inclusive, of a top-level def.

    Decorators are included in the span.
    """
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol:
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            return start, node.end_lineno
    raise MutationError(f"top-level function {symbol!r} not found")


def _nth_index(text, needle, occurrence):
    idx = -1
    for _ in range(occurrence):
        idx = text.find(needle, idx + 1)
        if idx < 0:
            return -1
    return idx


def apply_mutation(source, symbol, find, replace, occurrence=1):
    """Apply one textual replacement inside ``symbol`` and validate it.

    Validation rules (any violation raises MutationError):
      * ``find`` must occur at least ``occurrence`` times within the symbol.
      * The mutated module must parse.
      * The AST must change (rejects formatting/comment-only edits).
      * Exactly one source line is changed, added, or removed.
      * The changed line lies inside the target symbol.
    """
    if not find:
        raise MutationError("empty find string")
    start, end = symbol_span(source, symbol)
    lines = source.splitlines(keepends=True)
    prefix = "".join(lines[: start - 1])
    body = "".join(lines[start - 1 : end])
    suffix = "".join(lines[end:])

    idx = _nth_index(body, find, occurrence)
    if idx < 0:
        raise MutationError(
            f"occurrence {occurrence} of {find!r} not found in {symbol!r}"
        )
    new_body = body[:idx] + replace + body[idx + len(find) :]
    mutated = prefix + new_body + suffix

    try:
        new_tree = ast.parse(mutated)
    except SyntaxError as exc:
        raise MutationError(f"mutated source does not parse: {exc}") from exc
    if ast.dump(ast.parse(source)) == ast.dump(new_tree):
        raise MutationError("mutation does not change the AST (formatting-only)")

    changed = changed_line_numbers(source, mutated)
    if len(changed) != 1:
        raise MutationError(f"expected exactly one changed line, got {len(changed)}")
    line_no = changed[0]
    if not start <= line_no <= end:
        raise MutationError("changed line falls outside the target symbol")
    return mutated


def changed_line_numbers(a, b):
    """1-based line numbers (in ``a``) touched by the edit a -> b.

    A pure insertion is reported at the insertion point, so the count equals
    the number of distinct changed/removed/inserted lines.
    """
    a_lines = a.splitlines(keepends=True)
    b_lines = b.splitlines(keepends=True)
    out = []
    sm = difflib.SequenceMatcher(a=a_lines, b=b_lines, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        span = max(i2 - i1, j2 - j1)
        out.extend(range(i1 + 1, i1 + 1 + span))
    return out


def unified_diff(path, before, after, context=3):
    """Unified diff with git-style a/ b/ headers. Both inputs must end in \\n."""
    if not before.endswith("\n") or not after.endswith("\n"):
        raise MutationError("file without trailing newline is not supported")
    diff = "".join(
        difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
            n=context,
        )
    )
    if not diff:
        raise MutationError("empty diff")
    return diff


def diff_stats(diff):
    added = removed = hunks = 0
    for line in diff.splitlines():
        if line.startswith("@@"):
            hunks += 1
        elif line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    return {"hunks": hunks, "added": added, "removed": removed}


def excerpt(source, symbols, padding=2):
    """Bounded excerpt covering the given top-level symbols plus padding."""
    spans = [symbol_span(source, s) for s in symbols]
    lines = source.splitlines(keepends=True)
    start = max(1, min(s for s, _ in spans) - padding)
    end = min(len(lines), max(e for _, e in spans) + padding)
    return start, end, "".join(lines[start - 1 : end])
