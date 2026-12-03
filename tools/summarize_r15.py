"""Audit intermediate currents without choosing a winner from a local grid."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import summarize_r14 as prev

PROFILES=("trim_plus","upper_only","trim_minus","matched_same")
REFS={"spaced":{"local":(533,520),"broad":(29,284)},
      "compact":{"local":(527,535),"broad":(36,257)}}


def metrics(rows):
    n=Counter(v[0] for v in rows.values())
    return n[prev.CROSS],sum(n[k] for k in prev.BODY)


def field_off(path, grid, base):
    """Reuse straight neutral paths at identical speed / inlet coordinates.

    Charge zero and the same geometry make paths independent of which
    pair's assignment they replace. Duplicate species/current weights are
    retained so the counterfactual has the same keys as each charged run.
    """
    fields = ("beta","ray") if grid=="broad" else (
        "beta","heading_y_deg","heading_z_deg","rho_m","phi_deg")
    neutral={}
    def normalize(k):
        return tuple(map(float,k)) if grid=="local" else k
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            if r["species"] != "He0":
                continue
            k=normalize(tuple(r[c] for c in fields))
            item=(r["outcome"],r["object"],tuple(float(r[c]) for c in ("x_m","y_m","z_m")))
            assert neutral.setdefault(k,item)==item
    return {k:neutral[normalize((k[1],*k[4:]))] for k in base}


def detail(base,trial):
    m=prev.compare(base,trial)
    return {
        "crossings":metrics(trial)[0],"body_hits":metrics(trial)[1],
        "new_crossings":m["new_crossings"],
        "new_body_hits":m["new_body_hits"],
        "body_hits_net":m["body_hits_net"],
        "unknown":sum(v[0]=="unresolved" for v in trial.values()),
        "cross_by_beta_species_current":m["cross_by_beta_species_current"],
        "outside_redirected_to_hardware":sum(base[k][0]=="outside_at_payload_plane" and v[0] in prev.BODY
                                             for k,v in trial.items()),
        "paired_outcome_transitions":m["paired_outcome_transitions"],
        "by_pair":{p:metrics({k:v for k,v in trial.items() if k[0]==p}) for p in "ABCD"},
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",type=Path)
    p.add_argument("r12_runs",type=Path)
    p.add_argument("r13_runs",type=Path)
    p.add_argument("--make-subsets",action="store_true")
    args=p.parse_args()
    res={}
    for lay in prev.LAYOUTS:
        res[lay]={}
        for grid,folder,n in (("local",args.r13_runs,1405),("broad",args.r12_runs,6000)):
            base=prev.load(folder/f"{lay}-base.csv",grid)
            trials={v:prev.load(args.runs/f"{lay}-{v}-{grid}.csv",grid) for v in PROFILES}
            assert len(base)==n and metrics(base)==REFS[lay][grid]
            assert all(t.keys()==base.keys() for t in trials.values())
            ids=base.keys() if grid=="local" else prev.selected(base,list(trials.values()))
            if args.make_subsets:
                if grid=="broad":
                    (args.runs/f"{lay}-broad-subset.json").write_text(json.dumps(sorted(ids))+"\n")
                continue
            off=field_off(folder/f"{lay}-base.csv",grid,base)
            res[lay][grid]={"n":n,"baseline":detail(base,base),"trials":{},
                            "field_off":detail(base,off),
                            "field_off_first_outcomes":dict(Counter(v[0] for v in off.values()))}
            res[lay][grid]["verification_cases"]=len(ids)
            for profile,r in trials.items():
                rerun={}
                for chk in ("half","far"):
                    rr=prev.load(args.runs/f"{lay}-{profile}-{grid}-{chk}.csv",grid)
                    assert rr.keys()==ids
                    cmp=prev.compare({k:r[k] for k in ids},rr)
                    rerun[chk]={
                        "changed_outcomes":sum(r[k][0]!=rr[k][0] for k in ids),
                        "changed_object_labels":sum(r[k][1]!=rr[k][1] for k in ids),
                        "new_crossings":cmp["new_crossings"],
                        "eliminated_crossings":cmp["eliminated_crossings"],
                    }
                res[lay][grid]["trials"][profile]={**detail(base,r),"numerical":rerun}
            if grid=="broad":
                replay=prev.load(args.runs/f"{lay}-same-broad-reference.csv",grid)
                assert replay.keys()==ids
                res[lay][grid]["baseline_replay"]={k:sum(replay[i][j]!=base[i][j] for i in ids)
                  for k,j in (("category",0),("object",1),("rounded_endpoint",2))}
        if not args.make_subsets:
            res[lay]["improves_both_on_both"]= [p for p in PROFILES if all(
                all(a<b for a,b in zip(
                    (res[lay][g]["trials"][p]["crossings"],res[lay][g]["trials"][p]["body_hits"]), REFS[lay][g]))
                for g in ("local","broad"))]
    if not args.make_subsets:
        print(json.dumps(res,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
