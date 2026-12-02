"""Orion R1.2: matched incidence grid and survey of two axial pack spacings.

blender -b models/shield-r0/Orion-Shield-R0.blend -t 1 --python-exit-code 1 \
    -P tools/compare_r12.py -- --layout compact --output /tmp/compact.csv

The R0 scene is modified in memory only. Common structure is NOT redesigned.
"""
import argparse
import csv
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trace_r1 as r1

HEADINGS = {"axial": (0, 0), "+y": (2, 0), "-y": (-2, 0),
            "+z": (0, 2), "-z": (0, -2)}
R0_PITCH, COMPACT_PITCH = 3.37, 2.60
UPSTREAM = -120.0


def rays():
    yield "center", 0.0, 0.0
    for radius in (1.5, 2.95, 4.5):
        for k in range(8):
            phi = k * math.pi / 4
            yield f"r{radius}-{k}", radius * math.cos(phi), radius * math.sin(phi)


def sample(heading):
    return [(beta, species, current, f"{heading}:{tag}", y, z)
            for beta in r1.BETAS
            for species in r1.SPECIES
            for current in ((30., 100.) if r1.SPECIES[species][1] else (0.,))
            for tag, y, z in rays()]


def initial_conditions(cases, start, strength, wires, tail=True):
    """Match the ray's field-free intercept on x=0, not its launch y/z.

    Compute first-order direction and transverse displacement accumulated
    from infinity through the omitted dipole tail. Use t=1/(1+ell/L)
    with ell arclength upstream from launch, L=abs(start). The change in
    x shifts the arclength needed to reach the plane; subtract that shift
    along u. This is a weak-field approximation, checked by launch sweeps.
    """
    slopes = np.tan(np.deg2rad([HEADINGS[c[3].split(":")[0]] for c in cases]))
    p = np.c_[np.full(len(cases), start),
              np.array([c[4:] for c in cases]) + start * slopes]
    u = np.c_[np.ones(len(cases)), slopes]
    u /= np.linalg.norm(u, axis=1)[:, None]
    moving = np.flatnonzero(strength[:, 0])
    if not tail or not len(moving):
        return p, u
    along = u[moving].copy()
    pp = p[moving]
    delta_u, delta_r = np.zeros_like(pp), np.zeros_like(pp)
    nodes, weights = np.polynomial.legendre.leggauss(16)
    for t, w in zip(.5*(nodes+1), .5*weights):
        ell = abs(start) * (1/t - 1)
        kick = strength[moving] * np.cross(along, r1.field(pp - ell * along, wires))
        weighted = kick * (abs(start) * w / t**2)
        delta_u += weighted
        delta_r += ell * weighted
    p[moving] += delta_r - (delta_r[:, :1] / along[:, :1]) * along
    uu = along + delta_u
    u[moving] = uu / np.linalg.norm(uu, axis=1)[:, None]
    return p, u


def self_test():
    r1.self_test()
    from unittest.mock import patch
    case = [(.9, "H+", 100, "axial:center", 0., 0.)]
    # Bz=K/|x|³ with test q/p scaling 1: the tail has closed-form
    # delta_u_y=-K/(2L²) and delta_y=-K/(2L).
    with patch.object(r1, "field", lambda p, w: np.c_[np.zeros((len(p), 2)), 80/(-p[:, 0])**3]):
        p, u = initial_conditions(case, -160., np.ones((1, 1)), None)
    np.testing.assert_allclose(p, [[-160, -.25, 0]], atol=1e-12)
    d = 80/(2*160**2)
    np.testing.assert_allclose(u, [[1/math.hypot(1,d), -d/math.hypot(1,d), 0]], atol=1e-12)
    p, u = initial_conditions([(.9, "H0", 0, "+z:test", 0., 4.5)], -320, np.zeros((1, 1)), None)
    np.testing.assert_allclose(p[0] - p[0,0]/u[0,0]*u[0], [0, 0, 4.5], atol=1e-12)


def geometry(layout):
    import bpy
    if layout == "compact":
        for col in bpy.context.scene.collection.children:
            prefix = col.name.split(" ")[0]
            if prefix in ("05", "06", "07", "08"):
                dx = (int(prefix)-5) * (COMPACT_PITCH-R0_PITCH)
                for obj in col.objects:
                    assert obj.parent is None
                    obj.location.x += dx
        bpy.context.view_layer.update()
    wires, bvh, objects = r1.blender_inputs()
    centers = [float((w[0][:, 0].max()+w[0][:, 0].min())/2) for w in wires.values()]
    pitch = R0_PITCH if layout == "spaced" else COMPACT_PITCH
    np.testing.assert_allclose(centers, 3.26+pitch*np.arange(4), atol=1e-5)
    print(f"{layout} center x = {centers}", flush=True)
    return wires, bvh, objects


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=("spaced", "compact"), default="spaced")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--start", type=float, default=-320)
    parser.add_argument("--step", type=float, default=.25)
    parser.add_argument("--after-origin", type=float, default=240)
    parser.add_argument("--no-tail", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--example", action="store_true", help="Export helium and neutral control path")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    self_test()
    if args.self_test:
        print("R1.1 + incoming tail and incidence reference checks passed")
        return
    if not args.output or not (args.start < UPSTREAM and 0 < args.step <= .5 and args.after_origin >= 150):
        parser.error("Provide output, launch x < -120 m, and valid step/path budget")
    wires, bvh, objects = geometry(args.layout)
    if args.example:
        cases = [(.9, s, q, "-y:r4.5-0", 4.5, 0.) for s,q in (("He+",30.),("He0",0.))]
        rows = []
        outcomes = r1.trace("A", wires["A"], bvh, objects, args.step, args.start,
                            sample=cases, initialize=lambda c, x, q, w: initial_conditions(c,x,q,w,not args.no_tail),
                            upstream=UPSTREAM, after_origin=args.after_origin,
                            observer=lambda i, p: rows.append((cases[i][1], *p.copy())))
        with args.output.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("species", "x_m", "y_m", "z_m"))
            writer.writerows((s, *(f"{v:.6f}" for v in xyz)) for s,*xyz in rows if xyz[0] >= -16)
        print(outcomes, flush=True)
        return
    with args.output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("pair beta species MAturn ray outcome object x_m y_m z_m".split())
        for pair in "ABCD":
            for heading in HEADINGS:
                rows = r1.trace(pair, wires[pair], bvh, objects, args.step, args.start,
                                sample=sample(heading),
                                initialize=lambda c, x, q, w: initial_conditions(c,x,q,w,not args.no_tail),
                                upstream=UPSTREAM, after_origin=args.after_origin)
                writer.writerows(rows)
                f.flush()
                print(f"{pair} {heading}: {len(rows)}", flush=True)


if __name__ == "__main__":
    main()
