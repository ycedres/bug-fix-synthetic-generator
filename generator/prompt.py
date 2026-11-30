"""Render the model-facing user prompt from an issue + buggy context.

Only issue fields and buggy repository content are included. Never the PR
text, the corrective diff, the mutation type, or hidden tests.
"""


def render_user_prompt(record):
    issue = record["issue"]
    lines = [
        "Repository: saltstack/salt",
        "",
        f"Issue: {issue['title']}",
        "",
        issue["description"],
        "",
        "Steps to reproduce:",
    ]
    lines += [f"{i}. {s}" for i, s in enumerate(issue["steps_to_reproduce"], 1)]
    lines += [
        "",
        f"Expected behavior: {issue['expected_behavior']}",
        f"Actual behavior: {issue['actual_behavior']}",
    ]
    for f in record["repository_before"]["files"]:
        if f.get("excerpt"):
            where = f"{f['path']} (lines {f['start_line']}-{f['end_line']} of {f['total_lines']})"
        else:
            where = f["path"]
        lines += ["", f"Relevant file: {where}", "```python", f["content"].rstrip("\n"), "```"]
    lines += ["", "Produce a unified diff (paths a/<file> and b/<file>) that fixes the issue."]
    return "\n".join(lines)
