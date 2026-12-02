"""Audit matched runs and produce compact, deterministic JSON evidence.

python tools/summarize_r12.py RUN_DIR > docs/evidence/r12/checks.json
"""
from collections import Counter
import csv
import json
import math
from pathlib import Path
import sys

KEYS = ("pair", "beta", "species", "MAturn", "ray")
LAYOUTS = ("spaced", "compact")
VARIANTS = ("base", "half", "far", "raw", "long")


def read(path):
    rows = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            key = tuple(r[k] for k in KEYS)
            assert key not in rows
            rows[key] = (r["outcome"], r["object"],
                         tuple(float(r[k]) for k in ("x_m","y_m","z_m")))
    assert len(rows) == 8000, (path, len(rows))
    return rows


def diff(a, b):
    assert a.keys() == b.keys()
    changes = Counter()
    distance = []
    for k, (oa, ob) in ((k, (a[k], b[k])) for k in a):
        if oa[0] != ob[0]:
            changes[f"{oa[0]} -> {ob[0]}"] += 1
        if oa[:2] == ob[:2]:
            distance.append(math.dist(oa[2],ob[2]))
    return {"category_changes": sum(changes.values()), "transitions": dict(changes),
            "object_changes": sum(a[k][1] != b[k][1] for k in a),
            "max_endpoint_shift_same_category_object_m": round(max(distance, default=0),6)}


def counts(rows):
    by_case = {}
    for (pair,beta,sp,current,ray), result in rows.items():
        area = "outer" if ":r4.5-" in ray else "inner"
        key = "/".join((pair,beta,sp,current,area))
        by_case.setdefault(key, Counter())[result[0]] += 1
    return by_case


def crossing_keys(runs):
    keys = sorted(set(k for rows in runs.values() for k, v in rows.items()
                      if v[0] == "protected_plane_crossing"))
    return [{"case": k, "outcome": {variant: rows[k][0] for variant,rows in runs.items()}}
            for k in keys]


def handover(path, base):
    # Reuse the exact single-pair endpoints from the baseline layout.
    def baseline(state):
        return {(sp,ray): result for (pair,beta,sp,current,ray), result in base.items()
                if pair == state[0] and beta == "0.9" and current == "100.0"}

    def load(state):
        with (path / f"snapshot-{state}.csv").open(newline="") as f:
            data = list(csv.DictReader(f))
        rows = {(r["species"],r["ray"]):
                (r["outcome"], r["object"], tuple(map(float, (r["x_m"], r["y_m"], r["z_m"]))))
                for r in data}
        assert len(data) == len(rows) == 375
        return rows

    states = {"A100": baseline("A100"), "B100": baseline("B100")}
    mixed = ("A75_B25", "A50_B50", "A25_B75")
    states.update({state: load(state) for state in (*mixed, "BothOff")})
    half = {state: diff(states[state], load(f"{state}-half")) for state in mixed}
    keys = states["A100"].keys()
    assert len(keys) == 375 and all(keys == rows.keys() for rows in states.values())
    for (sp, ray), row in states["BothOff"].items():
        neutral = base[("A", "0.9", "H0", "0.0", ray)]
        assert row == neutral, (sp,ray,row,neutral)
    cross = {k for state in ("A100","B100") for k,v in states[state].items()
             if v[0] == "protected_plane_crossing"}
    return {
        label: {"counts": Counter(v[0] for v in rows.values()),
                "protected_crossing_rays": sorted(k for k,v in rows.items()
                                                 if v[0] == "protected_plane_crossing"),
                "half_step_comparison": half.get(label),
                "crossings_not_seen_at_either_endpoint": sorted(k for k,v in rows.items()
                            if v[0] == "protected_plane_crossing" and k not in cross)}
        for label,rows in states.items()
    }


def main(path):
    runs = {lo: {v: read(path / f"{lo}-{v}.csv") for v in VARIANTS} for lo in LAYOUTS}
    base = runs["spaced"]["base"]
    neutral = [k for k in base if k[3] == "0.0"]
    assert len(neutral) == 2000
    for series in runs.values():
        for rows in series.values():
            assert rows.keys() == base.keys()
            # Neutral trajectories are straight lines. Mesh ray endpoints
            # can differ by roundoff or by which hardware the ray strikes.
            for k in neutral:
                n = rows[k]
                if n[0] == "protected_plane_crossing":
                    raise AssertionError((k,n))
                ref = series["base"][k]
                assert n[:2] == ref[:2], (k,n,ref)
                assert math.dist(n[2],ref[2]) < 3e-5, (k,n,ref)
    result = {"rays_per_layout": len(base), "neutral_rays_per_layout": len(neutral),
              "baseline_layout_delta": diff(base, runs["compact"]["base"]),
              "layouts": {}}
    for lo, series in runs.items():
        ref = series["base"]
        crosses = crossing_keys(series)
        persist = [e["case"] for e in crosses if all(e["outcome"][v] == "protected_plane_crossing"
                   for v in ("base","half","far","long"))]
        result["layouts"][lo] = {
            "checks_against_baseline": {v: diff(ref, series[v]) for v in VARIANTS if v != "base"},
            "baseline_counts": Counter(row[0] for row in ref.values()),
            "baseline_counts_by_pair_beta_species_current_region": counts(ref),
            "crossings_in_any_variant": crosses,
            "crossings_in_all_corrected_variants": persist,
        }
    result["static_handover_spaced_0.9c"] = handover(path, base)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
