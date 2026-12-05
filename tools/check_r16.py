"""Audit matched contact exports against R1.2; optionally compare a half-step rerun."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

from export_r16 import OUTCOMES_WITH_CONTACT, SCHEMA, kinetic_mev, ray_id


def validate_row(r):
    s = r["source"]
    assert r["schema"] == SCHEMA and r["source_id"] == ray_id(s)
    assert r["field"] in ("off", "same")
    assert r["active_ma_turn"] == (s["nominal_ma_turn"] if r["field"] == "same" else 0)
    assert math.isclose(r["kinetic_mev"], kinetic_mev(s["species"], s["beta"]), abs_tol=1e-8)
    assert all(map(math.isfinite, r["endpoint_m"]))
    c = r["contact"]
    assert bool(c) == (r["outcome"] in OUTCOMES_WITH_CONTACT) == bool(r["object"])
    if c:
        u, n = c["direction"], c["mesh_normal"]
        assert len(u) == len(n) == len(c["position_m"]) == 3
        assert math.isclose(math.hypot(*u), 1., abs_tol=1e-7)
        assert math.isclose(math.hypot(*n), 1., abs_tol=1e-7)
        assert math.isclose(c["cos_incidence_abs"], abs(sum(a*b for a,b in zip(u,n))), abs_tol=1e-8)
        assert math.dist(c["position_m"], r["endpoint_m"]) < 1e-6
        assert c["mesh_triangle"] >= 0


def load(path):
    paired = defaultdict(dict)
    run = set()
    for line in path.read_text().splitlines():
        r = json.loads(line)
        validate_row(r)
        run.add(tuple(r[k] for k in ("layout", "scene_sha256", "near_step_m", "launch_x_m")))
        row = paired[r["source_id"]]
        assert r["field"] not in row
        row[r["field"]] = r
    assert len(run) == 1
    for v in paired.values():
        assert v.keys() == {"off", "same"}
        assert v["off"]["source"] == v["same"]["source"]
    return paired, run.pop()


def previous(path):
    charged, neutral = {}, {}
    with path.open(newline="") as s:
        for r in csv.DictReader(s):
            data = (r["outcome"], r["object"], [float(r[c]) for c in ("x_m","y_m","z_m")])
            b, sp, ma, ray = float(r["beta"]), r["species"], float(r["MAturn"]), r["ray"]
            if sp == "He0":
                assert neutral.setdefault((b, ray), data) == data
            elif sp != "H0":
                key = ray_id(dict(pair=r["pair"], beta=b, species=sp, nominal_ma_turn=ma, ray=ray))
                assert key not in charged
                charged[key] = data
    return charged, neutral


def angles(by_id, mode):
    bins = defaultdict(list)
    for s in by_id.values():
        r = s[mode]
        if r["contact"]:
            bins[r["outcome"]].append(math.degrees(math.acos(r["contact"]["cos_incidence_abs"])))
    return {k: {"n": len(v), "median_deg": statistics.median(v), "max_deg": max(v)} for k,v in bins.items()}


def selected(by_id):
    # All direct crossings plus up to six per source species/speed/outcome pair.
    groups = defaultdict(list)
    keep = set()
    for rid, v in by_id.items():
        a, b = v["off"]["outcome"], v["same"]["outcome"]
        s = v["same"]["source"]
        if "protected_plane_crossing" in (a, b):
            keep.add(rid)
        groups[s["species"], s["beta"], a, b].append(rid)
    for ids in groups.values():
        keep.update(sorted(ids, key=lambda x: hashlib.sha256(x.encode()).digest())[:6])
    return sorted(keep)


def verify(pa, args):
    charged, neutral = previous(args.reference)
    assert pa.keys() == charged.keys()
    stats = {f: {"outcome_disagreements": 0, "object_disagreements": 0, "max_endpoint_delta_m": 0.}
             for f in ("off","same")}
    for k, v in pa.items():
        for f, r in v.items():
            ref = charged[k] if f == "same" else neutral[r["source"]["beta"], r["source"]["ray"]]
            s = stats[f]
            s["outcome_disagreements"] += r["outcome"] != ref[0]
            s["object_disagreements"] += r["object"] != ref[1]
            s["max_endpoint_delta_m"] = max(s["max_endpoint_delta_m"], math.dist(r["endpoint_m"], ref[2]))
    return stats


def half_compare(pa, ha):
    assert set(ha) == set(selected(pa))
    out = {}
    for mode in ("off", "same"):
        diffs = []
        change = Counter()
        for rid, s in ha.items():
            a, b = pa[rid][mode], s[mode]
            change["outcome"] += a["outcome"] != b["outcome"]
            change["object"] += a["object"] != b["object"]
            if a["contact"] and b["contact"] and a["object"] == b["object"]:
                dot = sum(x*y for x,y in zip(a["contact"]["direction"], b["contact"]["direction"]))
                diffs.append(math.degrees(math.acos(max(-1., min(1., dot)))))
        out[mode] = dict(compared_rays=len(ha), changed_outcomes=change["outcome"],
                         changed_objects=change["object"], matched_contacts=len(diffs),
                         median_chord_direction_delta_deg=statistics.median(diffs) if diffs else None,
                         max_chord_direction_delta_deg=max(diffs,default=None))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("export", type=Path)
    p.add_argument("reference", type=Path)
    p.add_argument("--half", type=Path)
    p.add_argument("--make-subset", type=Path)
    args = p.parse_args()
    pa, (layout, scene, step, start) = load(args.export)
    assert len(pa) == 6000
    if args.make_subset:
        args.make_subset.write_text(json.dumps(selected(pa)) + "\n")
    result = dict(layout=layout, scene_sha256=scene, near_step_m=step, launch_x_m=start, paired=len(pa),
                  r12_replay=verify(pa, args))
    result["first_outcomes"] = {f: dict(Counter(v[f]["outcome"] for v in pa.values())) for f in ("off","same")}
    result["incidence"] = {f: angles(pa,f) for f in ("off","same")}
    if args.half:
        half, hmeta = load(args.half)
        assert hmeta == (layout, scene, step/2, start)
        result["half_step"] = half_compare(pa, half)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
