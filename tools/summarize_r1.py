"""Summarize an Orion R1 trajectory CSV; optionally compare a repeated run."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path


def load(path):
    keys = ("pair", "beta", "species", "MAturn", "ray")
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    out = {tuple(r[k] for k in keys): r for r in rows}
    if not rows or len(out) != len(rows):
        raise SystemExit(f"{path}: empty CSV or duplicate trajectories")
    return out


def describe(rows):
    neutral = [r for r in rows.values() if r["species"] in {"H0", "He0"}]
    off = [r for r in rows.values() if not float(r["MAturn"])]
    if not neutral or not off or any(r["outcome"] != "front" for r in off):
        raise SystemExit("Missing or unexpected ballistic controls")
    return {"count": len(rows), "controls_field_off": len(off),
            "controls_neutral": len(neutral),
            "outcomes": dict(Counter(r["outcome"] for r in rows.values())),
            "protected_crossings": [r for r in rows.values()
                                    if r["outcome"] == "protected_plane_crossing"]}


def compare(base, other):
    if base.keys() != other.keys():
        raise SystemExit("Trajectories differ; cannot compare runs")
    by_outcome = Counter((a["outcome"], other[k]["outcome"]) for k, a in base.items()
                         if a["outcome"] != other[k]["outcome"])
    xyz = ("x_m", "y_m", "z_m")
    def pos(r):
        return [float(r[c]) for c in xyz]
    return {"changed_outcome": sum(by_outcome.values()),
            "outcome_transitions": {f"{a} -> {b}": n for (a, b), n in by_outcome.items()},
            "changed_first_object": sum(a["object"] != other[k]["object"] for k, a in base.items()),
            "max_same_object_hit_delta_m": max(
                (math.dist(pos(a), pos(other[k])) for k, a in base.items()
                 if a["object"] and a["object"] == other[k]["object"]), default=0)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("comparison", type=Path, nargs="*")
    args = parser.parse_args()
    base = load(args.baseline)
    result = {"baseline": describe(base), "comparisons": {}}
    for path in args.comparison:
        other = load(path)
        result["comparisons"][path.name] = {"run": describe(other), "delta": compare(base, other)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
