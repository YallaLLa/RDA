"""Read only: python impact.py graph.json changed-id [changed-id ...]."""
import argparse
import json
from graphlib import TopologicalSorter, CycleError
from pathlib import Path

def impact(rows, changed):
    if not isinstance(rows, list):
        raise ValueError("Expected array")
    deps = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected object")
        key, parents = row.get("id"), row.get("needs")
        if not isinstance(key,str) or not key.strip() or key in deps:
            raise ValueError("Invalid or duplicate id")
        if not isinstance(parents,list) or not all(isinstance(p,str) and p.strip() for p in parents):
            raise ValueError("Invalid needs for " + key)
        deps[key] = set(parents)
    changed = set(changed)
    missing = changed.union(*deps.values()).difference(deps)
    if missing:
        raise ValueError("Missing ids: " + ", ".join(sorted(missing)))
    try:
        order = list(TopologicalSorter({k:sorted(v) for k,v in deps.items()}).static_order())
    except CycleError as exc:
        raise ValueError("Circular dependency: " + " -> ".join(exc.args[1])) from exc
    seen = set(changed)
    results = []
    for k in order:
        upstream = sorted(deps[k] & seen)
        if k in changed or upstream:
            results.append({"id":k, "status":"changed" if k in changed else "recheck", "via":upstream})
            seen.add(k)
    return results

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("changed", nargs="+")
    args = p.parse_args()
    try:
        print(json.dumps(impact(json.loads(args.file.read_text("utf-8-sig")),args.changed),indent=2))
    except (OSError,ValueError) as exc:
        p.error(str(exc))
