"""Single controlled semantic mutation, excerpting, and diff generation."""

import ast
import difflib


class MutationError(ValueError):
    """Raised when a mutation spec is invalid or not a single semantic change."""


_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _span(node):
    return min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno


def symbol_span(source, symbol):
    """Return (start_line, end_line), 1-based inclusive, of a symbol.

    ``symbol`` is a top-level function name, a top-level class name (the whole
    class), or ``Class.method`` for a method defined directly in a top-level
    class. Decorators are included in the span.
    """
    tree = ast.parse(source)
    if "." in symbol:
        cls_name, meth = symbol.split(".", 1)
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == cls_name:
                for sub in node.body:
                    if isinstance(sub, _DEFS) and sub.name == meth:
                        return _span(sub)
        raise MutationError(f"method {symbol!r} not found")
    for node in tree.body:
        if isinstance(node, _DEFS + (ast.ClassDef,)) and node.name == symbol:
            return _span(node)
    raise MutationError(f"top-level function {symbol!r} not found")


def _nth_index(text, needle, occurrence):
    idx = -1
    for _ in range(occurrence):
        idx = text.find(needle, idx + 1)
        if idx < 0:
            return -1
    return idx


# Upper bound for multi-line mutations (spec key ``max_changed_lines``).
MAX_CHANGED_LINES_LIMIT = 4


def apply_mutation(source, symbol, find, replace, occurrence=1, max_changed_lines=1):
    """Apply one textual replacement inside ``symbol`` and validate it.

    Validation rules (any violation raises MutationError):
      * ``find`` must occur at least ``occurrence`` times within the symbol.
      * The mutated module must parse.
      * The AST must change (rejects formatting/comment-only edits).
      * Between 1 and ``max_changed_lines`` source lines are changed, added,
        or removed (default 1; at most MAX_CHANGED_LINES_LIMIT), and they form
        one contiguous block, so the fix is a single hunk.
      * Every changed line lies inside the target symbol.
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

    if not 1 <= max_changed_lines <= MAX_CHANGED_LINES_LIMIT:
        raise MutationError(f"max_changed_lines must be 1..{MAX_CHANGED_LINES_LIMIT}")
    changed = changed_line_numbers(source, mutated)
    if not changed:
        raise MutationError("mutation changes no line")
    if len(changed) > max_changed_lines:
        if max_changed_lines == 1:
            raise MutationError(f"expected exactly one changed line, got {len(changed)}")
        raise MutationError(
            f"expected at most {max_changed_lines} changed lines, got {len(changed)}")
    if changed != list(range(changed[0], changed[0] + len(changed))):
        raise MutationError("changed lines are not one contiguous block")
    if not (start <= changed[0] and changed[-1] <= end):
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
