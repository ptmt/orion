"""Audit paired outcome transitions and numerical sensitivity in R1.4."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

LAYOUTS=("spaced","compact")
VARIANTS=("reversed","opposed")
CROSS="protected_plane_crossing"
BODY={"magnet_hardware","support"}
KEY={"broad":"pair beta species MAturn ray".split(),
     "local":"pair beta species MAturn heading_y_deg heading_z_deg rho_m phi_deg".split()}


def load(path,grid):
    out={}
    with path.open(newline="") as s:
        for r in csv.DictReader(s):
            if r["species"] in {"H0","He0"}:
                continue
            k=tuple(r[c] for c in KEY[grid])
            assert k not in out
            out[k]=(r["outcome"],r["object"],tuple(float(r[c]) for c in ("x_m","y_m","z_m")))
    return out


def baseline_path(folder,lay,grid):
    return folder / f"{lay}-base.csv"


def compare(base,trial):
    assert base.keys()==trial.keys()
    def cases(outcome):
        return {k for k,v in outcome.items() if v[0]==CROSS}
    old,new=cases(base),cases(trial)
    to_body={k for k in trial if trial[k][0] in BODY and base[k][0] not in BODY}
    return {
        "outcomes":dict(Counter(v[0] for v in trial.values())),
        "paired_outcome_transitions":dict(Counter(f"{base[k][0]} -> {trial[k][0]}" for k in base)),
        "new_crossings":len(new-old), "eliminated_crossings":len(old-new),
        "crossings_retained":len(old&new),
        "eliminated_crossing_new_destinations":dict(Counter(trial[k][0] for k in old-new)),
        "body_hits_net":sum(r[0] in BODY for r in trial.values())-sum(r[0] in BODY for r in base.values()),
        "new_body_hits":len(to_body),
        "new_body_hit_objects":dict(Counter(re.sub(r"\.\d+$","",trial[k][1]) for k in to_body)),
        "cross_by_beta_species_current":dict(Counter("/".join(k[1:4]) for k in new)),
        "cross_by_pair":dict(Counter(k[0] for k in new)),
        "cross_by_azimuth":dict(Counter((k[4].split(":",1)[1] if len(k)==5 else k[7]) for k in new)),
    }


def convergence(ref, variants):
    out={}
    for v,rows in variants.items():
        assert rows and rows.keys()<=ref.keys()
        t=compare({k:ref[k] for k in rows},rows)
        t["changed_hardware_label"]=sum(rows[k][1]!=ref[k][1] for k in rows)
        t["checked_cases"]=len(rows)
        if v=="same":
            t["exact_row_mismatches"]=sum(rows[k]!=ref[k] for k in rows)
        out[v]=t
    return out


def selected(base, trials):
    # All positive cases, plus deterministic examples of every changed
    # pair / speed / species / current / outcome combination in either variant.
    ids=set(k for rows in (base,*trials) for k,v in rows.items() if v[0]==CROSS)
    for t in trials:
        strata=set()
        for k,r in sorted(t.items()):
            o=base[k][0]
            key=(*k[:4],o,r[0])
            if o!=r[0] and key not in strata:
                strata.add(key)
                ids.add(k)
    return ids


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",type=Path)
    p.add_argument("r12_runs",type=Path)
    p.add_argument("r13_runs",type=Path)
    p.add_argument("--make-subsets",action="store_true")
    args=p.parse_args()
    res={}
    for lay in LAYOUTS:
        res[lay]={}
        for grid,folder,n in (("local",args.r13_runs,1405),("broad",args.r12_runs,6000)):
            if grid=="local" and args.make_subsets:
                continue
            base=load(baseline_path(folder,lay,grid),grid)
            trials={v:load(args.runs/f"{lay}-{v}-{grid}.csv",grid) for v in VARIANTS}
            assert len(base)==n and all(t.keys()==base.keys() for t in trials.values())
            assert sum(r[0]==CROSS for r in base.values())=={
              ("spaced","broad"):29,("compact","broad"):36,
              ("spaced","local"):533,("compact","local"):527}[lay,grid]
            if args.make_subsets:
                ids=sorted(selected(base,list(trials.values())))
                (args.runs/f"{lay}-broad-subset.json").write_text(json.dumps(ids)+"\n")
                continue
            target={"charged_rays":n,"same_baseline":compare(base,base)}
            for v,trial in trials.items():
                checks={chk:load(args.runs/f"{lay}-{v}-{grid}-{chk}.csv",grid)
                        for chk in ("half","far")}
                expected=base.keys() if grid=="local" else selected(base,list(trials.values()))
                assert all(t.keys()==expected for t in checks.values())
                target[v]=compare(base,trial)
                target[v]["numerical_checks"]=convergence(trial,checks)
            if grid=="broad":
                same=load(args.runs/f"{lay}-same-broad-reference.csv",grid)
                assert same.keys()==selected(base,list(trials.values()))
                target["baseline_replay"]=convergence(base,{"same":same})["same"]
            res[lay][grid]=target
    if not args.make_subsets:
        print(json.dumps(res,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
