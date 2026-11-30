"""Family-level split assignment and cross-split leakage audit."""

import difflib
import hashlib
import json
import pathlib

SPLITS = ("train", "validation", "test")


def assign_split(family, seed, reserved=()):
    """Deterministic family -> split (~80/10/10) from a seeded hash.

    Families listed in ``reserved`` go to ``test`` regardless of the hash so the
    evaluation split is non-empty by construction.
    """
    if family in reserved:
        return "test"
    h = int(hashlib.sha256(f"{seed}:{family}".encode()).hexdigest(), 16) % 100
    if h < 80:
        return "train"
    if h < 90:
        return "validation"
    return "test"


def load_manifest(path):
    path = pathlib.Path(path)
    if path.exists():
        return json.loads(path.read_text())
    return {"seed": None, "families": {}}


def update_manifest(manifest, families, seed, reserved=()):
    """Assign new families; never reassign an existing one."""
    if manifest.get("seed") is None:
        manifest["seed"] = seed
    reserved_set = set(manifest.get("reserved_test_families", [])) | set(reserved)
    manifest["reserved_test_families"] = sorted(reserved_set)
    fam_map = manifest.setdefault("families", {})
    for fam in sorted(set(families)):
        if fam not in fam_map:
            fam_map[fam] = assign_split(fam, manifest["seed"], manifest["reserved_test_families"])
    return manifest


def coverage_audit(records, max_per_file):
    """Count examples per source file and family; flag the per-file cap."""
    per_file, per_family = {}, {}
    for rec in records:
        p = rec["provenance"]
        per_file[p["source_file"]] = per_file.get(p["source_file"], 0) + 1
        per_family[p["template_family"]] = per_family.get(p["template_family"], 0) + 1
    violations = {f: n for f, n in sorted(per_file.items()) if n > max_per_file}
    return {
        "per_source_file": dict(sorted(per_file.items())),
        "per_family": dict(sorted(per_family.items())),
        "families_with_variants": sorted(f for f, n in per_family.items() if n > 1),
        "max_per_source_file": max_per_file,
        "violations": violations,
    }


def save_manifest(manifest, path):
    pathlib.Path(path).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def split_records(records, manifest):
    out = {s: [] for s in SPLITS}
    for rec in records:
        fam = rec["provenance"]["template_family"]
        out[manifest["families"][fam]].append(rec)
    return out


def assert_family_disjoint(split_map):
    seen = {}
    for split, recs in split_map.items():
        for rec in recs:
            fam = rec["provenance"]["template_family"]
            if seen.setdefault(fam, split) != split:
                raise AssertionError(f"family {fam} in {seen[fam]} and {split}")
    return True


def near_duplicate_audit(split_map, prompt_of, threshold=0.85):
    """Pairwise similarity across *different* splits for prompt, diff, symbol.

    Returns a list of findings; each finding is a dict. An empty list means no
    cross-split pair met the threshold (or there were no cross-split pairs).
    """
    items = []
    for split, recs in split_map.items():
        for rec in recs:
            items.append((split, rec))
    findings = []
    pairs = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (sa, ra), (sb, rb) = items[i], items[j]
            if sa == sb:
                continue
            pairs += 1
            pa, pb = ra["provenance"], rb["provenance"]
            if (pa["source_file"], pa["symbol"]) == (pb["source_file"], pb["symbol"]):
                findings.append({"a": ra["id"], "b": rb["id"], "kind": "same_symbol"})
            for kind, fa, fb in (
                ("prompt", prompt_of(ra), prompt_of(rb)),
                ("diff", ra["pull_request"]["diff"], rb["pull_request"]["diff"]),
            ):
                ratio = difflib.SequenceMatcher(None, fa, fb, autojunk=False).ratio()
                if ratio >= threshold:
                    findings.append(
                        {"a": ra["id"], "b": rb["id"], "kind": kind, "ratio": round(ratio, 3)}
                    )
    return {"cross_split_pairs": pairs, "threshold": threshold, "findings": findings}
