"""Reproduce the paired R1.3 annulus comparison from Blender traces."""
from collections import Counter
import csv
import json
from itertools import combinations
import math
from pathlib import Path
import sys

KEY = ("pair","beta","species","MAturn","heading_y_deg","heading_z_deg","rho_m","phi_deg")
LAYOUT = ("spaced", "compact")
VARIANTS = ("base", "half", "far")
CROSS = "protected_plane_crossing"
OUTSIDE = "outside_at_payload_plane"
REFERENCE = ("A","0.9","He+","30.0","-2.0","0","4.5","0")
TRIAL = "x15-r3.34-4.10"


def load(path):
    with path.open(newline="") as stream:
        out={}
        for r in csv.DictReader(stream):
            k = tuple(r[key] for key in KEY)
            assert k not in out
            out[k] = (r["stratum"], r["outcome"], r["object"],
                      [float(r[c]) for c in ("x_m","y_m","z_m")],
                      json.loads(r["annulus_hits_radius_m"]))
    assert len(out) == 1764, (path,len(out))
    return out


def equivalence(a,b):
    assert a.keys() == b.keys()
    return {"changes_baseline_outcome":sum(a[k][1]!=b[k][1] for k in a),
            "changes_hardware_label":sum(a[k][2]!=b[k][2] for k in a),
            "changed_candidate_hits":sum(a[k][4].keys()!=b[k][4].keys() for k in a)}


def summarize(rows, clearance):
    candidates = {}
    for c, objects in clearance.items():
        hit = [(k,row) for k,row in rows.items() if c in row[4]]
        labels = Counter(row[1] for k,row in hit)
        counts = Counter(k[1] for k,row in hit if row[1]==CROSS)
        candidates[c] = {
            "mesh_overlap_objects": objects,
            "annulus_first_contacts":len(hit),
            "previous_outcomes_of_contacts":dict(labels),
            "crossings_intercepted_by_beta":dict(counts),
            "crossings_missed_by_beta":dict(Counter(k[1] for k,row in rows.items()
                                                   if row[1]==CROSS and c not in row[4])),
            "neutral_controls_intercepted":sum(k[2]=="He0" for k,row in hit),
            "neutral_controls_previously_outside":sum(k[2]=="He0" and row[1]==OUTSIDE for k,row in hit),
        }
    return candidates


def main(directory, prior):
    published=json.loads(prior.read_text())
    res={"grid_size_per_layout":1764,"neutral_controls_per_layout":359,"trial":TRIAL,"layouts":{}}
    shared=None
    for lo in LAYOUT:
        clearance=json.loads((directory / f"{lo}-clearance.json").read_text())
        runs={v:load(directory / f"{lo}-{v}.csv") for v in VARIANTS}
        rows=runs["base"]
        shared = rows.keys() if shared is None else shared
        assert rows.keys()==shared
        ref=next(k for k in rows if k[0:4]==REFERENCE[0:4] and tuple(map(float,k[4:]))==(-2.,0.,4.5,0.))
        neut=("A","0.9","He0","0.0",*ref[4:])
        assert rows[ref][1]==CROSS and rows[neut][1]==OUTSIDE
        assert abs(rows[ref][3][1]-2.615076)<.0001
        assert math.isclose(rows[ref][4][TRIAL],3.355633,abs_tol=1e-5),rows[ref]
        assert math.isclose(rows[neut][4][TRIAL],3.976189,abs_tol=1e-5),rows[neut]
        assert sum(r[0]=="neutral" for r in rows.values())==359
        n_cross={k for k,r in rows.items() if r[1]==CROSS and r[0]=="anchor"}
        headings = {"axial":(0,0),"+y":(2,0),"-y":(-2,0),"+z":(0,2),"-z":(0,-2)}
        def numeric_key(k):
            return (k[0], float(k[1]), k[2], *map(float,k[3:]))
        expected = set()
        for pair,b,s,q,ray in published["layouts"][lo]["crossings_in_all_corrected_variants"]:
            heading, ring = ray.split(":")
            r,az = ring[1:].split("-")
            expected.add((pair,float(b),s,float(q),*headings[heading],float(r),int(az)*45))
        assert set(map(numeric_key,n_cross)) == expected
        for v in VARIANTS:
            assert all(r[1]!=CROSS for k,r in runs[v].items() if k[2]=="He0")
            assert all(r[1:3]==runs[v][k][1:3] and math.dist(r[3], runs[v][k][3])<3e-5
                       and r[4].keys()==runs[v][k][4].keys()
                       and all(abs(r[4][c]-runs[v][k][4][c])<3e-5 for c in r[4])
                       for k,r in rows.items() if k[2]=="He0")
        base=summarize(rows,clearance)
        for c,b in base.items():
            b["persistent_crossings_intercepted"] = sum(
                all(rr[k][1]==CROSS and c in rr[k][4] for rr in runs.values()) for k in rows)
            b["persistent_crossings_missed"] = sum(
                all(rr[k][1]==CROSS and c not in rr[k][4] for rr in runs.values()) for k in rows)
            b["per_variant_crossings_intercepted"] = {
                v:sum(r[1]==CROSS and c in r[4] for r in rr.values()) for v,rr in runs.items()}
        clearance_pairs=[]
        for a,b in combinations(sorted(c for c in clearance if not clearance[c]),2):
            if a.split("-")[0]==b.split("-")[0]:
                continue
            contacted = {k for k,r in rows.items() if {a,b} & r[4].keys()}
            counts = Counter(rows[k][1] for k in contacted)
            clearance_pairs.append({"annuli":[a,b],"new_first_contacts":len(contacted),
                                    "baseline_crossings_intercepted":counts[CROSS],
                                    "outside_neutral_controls_intercepted":sum(
                                        k[2]=="He0" and rows[k][1]==OUTSIDE for k in contacted)})
        clearance_pairs.sort(key=lambda c:(-c["baseline_crossings_intercepted"],
                                           c["outside_neutral_controls_intercepted"],c["annuli"]))
        res["layouts"][lo]={
            "baseline_outcomes":dict(Counter(r[1] for r in rows.values())),
            "crossings_by_group":dict(Counter(f"{k[1]}:{r[0]}" for k,r in rows.items() if r[1]==CROSS)),
            "crossing_count_each_run":{v:sum(r[1]==CROSS for r in rr.values()) for v,rr in runs.items()},
            "numerical_comparisons":{v:equivalence(rows,rr) for v,rr in runs.items() if v!="base"},
            "reference_pair":{"He+":rows[ref], "He0":rows[neut]},
            "sample_trial_persistent_miss_cases":[list(k) for k in rows if all(
                rr[k][1]==CROSS and TRIAL not in rr[k][4] for rr in runs.values())][:12],
            "candidates":base,
            "best_two_screen_geometry_only":clearance_pairs[0] if clearance_pairs else None,
        }
    print(json.dumps(res,indent=2,sort_keys=True))


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
