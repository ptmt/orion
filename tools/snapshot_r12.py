"""Static handover snapshots only; not a time-domain quench simulation."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_r12 as r12
import trace_r1 as r1

STATES = {"A100": (1., 0.), "A75_B25": (.75, .25), "A50_B50": (.5, .5),
          "A25_B75": (.25, .75), "B100": (0., 1.), "BothOff": (0., 0.)}


def mixed(wa, wb, a, b):
    parts = [(w, m) for w, m in ((wa, a), (wb, b)) if w]
    if not parts:
        return a
    return (*[np.concatenate([m[i] for w,m in parts]) for i in range(2)],
            np.concatenate([np.full(len(m[0]), w) for w,m in parts]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=("spaced","compact"), default="spaced")
    parser.add_argument("--state", choices=STATES, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--step", type=float, default=.25)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    wires, bvh, objects = r12.geometry(args.layout)
    wa, wb = STATES[args.state]
    w = mixed(wa,wb,wires["A"],wires["B"])
    pts = np.array([[-10,0,0],[0,2,1],[9,0,0]],float)
    if wa or wb:
        np.testing.assert_allclose(r1.field(pts,w),
          wa*r1.field(pts,wires["A"])+wb*r1.field(pts,wires["B"]), atol=1e-18,rtol=1e-12)
    cases = [(.9, s, 100. if wa or wb else 0., f"{h}:{tag}", y, z)
             for h in r12.HEADINGS for tag,y,z in r12.rays()
             for s in ("H+", "He+", "He2+")]
    rows = r1.trace(args.state, w, bvh, objects, args.step, -320, sample=cases,
                    initialize=r12.initial_conditions, upstream=r12.UPSTREAM, after_origin=240)
    with args.output.open("w", newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow("state beta species nominal_MAturn ray outcome object x_m y_m z_m".split())
        writer.writerows(rows)


if __name__ == "__main__":
    main()
