"""Orion R1.3: refine paired leakage seeds and score ideal peripheral annuli.

Uses the same Blender mesh, field and hit ordering as R1.2. The annuli are
zero-thickness diagnostic surfaces, scored along chords before the first
baseline hit. They do not change the field or model material transport.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_r12 as r12
import trace_r1 as r1

PLANES = (12., 15., 18.)
INNER = (3.00, 3.30, 3.34, 3.55)
OUTER = (4.10, 4.60)
CANDIDATES = tuple((x, ri, ro) for x in PLANES for ri in INNER for ro in OUTER)
AXIS = {"axial": 0, "+y": 0, "-y": 0, "+z": 1, "-z": 1}


def cases_from(evidence):
    keys = sorted({tuple(k) for lo in evidence["layouts"].values()
                   for k in lo["crossings_in_all_corrected_variants"]})
    assert len(keys) == 45
    cases = {}
    anchor = set()
    for pair, beta, species, ma, ray in keys:
        h, tag = ray.split(":")
        radius, index = tag[1:].split("-")
        rho, phi = float(radius), 45 * int(index)
        b, q = float(beta), float(ma)
        theta0 = r12.HEADINGS[h]
        for dr in (-.25, 0., .25):
            for dphi in (-7.5, 0., 7.5):
                for dh in (-.5, 0., .5):
                    gy, gz = theta0
                    if AXIS[h] == 0:
                        gy += dh
                    else:
                        gz += dh
                    key = (pair, b, species, q, gy, gz, round(rho+dr, 4), (phi+dphi)%360)
                    cases[key] = "local"
                    if dr == dphi == dh == 0:
                        anchor.add(key)
        for ap in (90., 135., 180., 225., 270.):
            key = (pair, b, species, q, *theta0, rho, ap)
            cases.setdefault(key, "off_sector")
    for key in anchor:
        cases[key] = "anchor"
    for _, b, _, _, hy, hz, rho, phi in list(cases):
        cases[("A", b, "He0", 0., hy, hz, rho, phi)] = "neutral"
    return cases


def radius_on_chord(a, b, x):
    if (a[0] < x <= b[0]) or (b[0] <= x < a[0]):
        t = (x-a[0])/(b[0]-a[0])
        return math.hypot(a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2]))
    return None


def init(cases, start, strength, wires):
    # Register heading tuples only inside this process. Values are exact
    # slope angles; the asymptotic initializer is unchanged.
    return r12.initial_conditions(cases, start, strength, wires)


def test_geometry_math():
    a, b = (-1., 1., 0.), (1., 3., 0.)
    assert radius_on_chord(a,b,0.) == radius_on_chord(b,a,0.) == 2.
    assert radius_on_chord(a,b,2.) is None
    assert radius_on_chord(a,a,-1.) is None
    # A crossing exactly at a shared vertex is recorded once.
    assert radius_on_chord(a,(0.,2.,0.),0.) == 2.
    assert radius_on_chord((0.,2.,0.),b,0.) is None


def project_clearance(xs):
    """Report mesh/surface overlaps. Triangulated shell only; no margins."""
    import bpy
    overlaps = {c: set() for c in CANDIDATES}
    dg = bpy.context.evaluated_depsgraph_get()
    for col in bpy.context.scene.collection.children:
        if col.name.split(" ")[0] not in {f"{i:02}" for i in range(1,9)}:
            continue
        for obj in col.objects:
            if obj.type not in {"CURVE","MESH"}:
                continue
            o = obj.evaluated_get(dg)
            mesh = o.to_mesh()
            try:
                mesh.calc_loop_triangles()
                vv = np.array([tuple(o.matrix_world @ v.co) for v in mesh.vertices])
                if not len(vv):
                    continue
                for x in xs:
                    if not vv[:,0].min() <= x <= vv[:,0].max():
                        continue
                    for tri in mesh.loop_triangles:
                        v = vv[list(tri.vertices)]
                        if not v[:,0].min() <= x <= v[:,0].max():
                            continue
                        pp = [p[1:] for p in v if p[0] == x]
                        for a,b in zip(v,np.roll(v,-1,axis=0)):
                            if min(a[0],b[0]) < x < max(a[0],b[0]):
                                pp.append(a[1:]+(b[1:]-a[1:])*(x-a[0])/(b[0]-a[0]))
                        # This mesh has no triangle exactly coincident with
                        # a scan plane. Treat an unexpected one conservatively.
                        if len(pp) == 3:
                            rmin = 0.
                        elif len(pp) == 2:
                            a,b = pp
                            d = b-a
                            dd = d@d
                            rmin = np.linalg.norm(a+(np.clip(-a@d/dd,0.,1.) if dd else 0)*d)
                        elif pp:
                            rmin = np.linalg.norm(pp[0])
                        else:
                            continue
                        rmax = max(np.linalg.norm(p) for p in pp)
                        for c in overlaps:
                            if c[0] == x and rmax >= c[1] and rmin <= c[2]:
                                overlaps[c].add(obj.name)
            finally:
                o.to_mesh_clear()
    return {name(c): sorted(names) for c,names in overlaps.items()}


def name(c):
    return f"x{c[0]:g}-r{c[1]:.2f}-{c[2]:.2f}"


def run_cases(rows, wires, bvh, objects, args):
    for pair in "ABCD":
        keys = [k for k in sorted(rows) if k[0] == pair]
        for offset in range(0,len(keys),192):
            kk = keys[offset:offset+192]
            cs = []
            for _,b,s,q,hy,hz,rho,phi in kk:
                angle = math.radians(phi)
                h = f"{hy:g},{hz:g}"
                r12.HEADINGS[h] = (hy,hz)
                cs.append((b,s,q,f"{h}:{rho:g},{phi:g}", rho*math.cos(angle),rho*math.sin(angle)))
            previous = [None]*len(kk)
            hits = [dict() for _ in kk]
            def observer(i,p):
                a = previous[i]
                if a is not None and max(a[0],p[0]) >= PLANES[0] and min(a[0],p[0]) <= PLANES[-1]:
                    for x in PLANES:
                        r = radius_on_chord(a,p,x)
                        if r is None:
                            continue
                        for ri in INNER:
                            for ro in OUTER:
                                if ri <= r <= ro:
                                    hits[i].setdefault(name((x,ri,ro)),round(r,8))
                previous[i] = tuple(p)

            out = r1.trace(pair,wires[pair],bvh,objects,args.step,args.start,
                           sample=cs,initialize=init,upstream=r12.UPSTREAM,
                           after_origin=args.budget,observer=observer)
            for k, trajectory, touched in zip(kk,out,hits):
                yield (*k,rows[k],*trajectory[5:], json.dumps(touched,sort_keys=True,separators=(",",":")))
            print(f"{pair}: {offset+len(kk)}/{len(keys)}",flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=("spaced","compact"), required=True)
    parser.add_argument("--evidence", type=Path, default=Path("docs/evidence/r12/checks.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--clearance", type=Path)
    parser.add_argument("--step", type=float, default=.25)
    parser.add_argument("--start", type=float, default=-320.)
    parser.add_argument("--budget", type=float, default=480.)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not (0 < args.step <= .25 and args.start < r12.UPSTREAM and args.budget >= 150):
        parser.error("Use step in (0,.25], a launch upstream of −120, and budget >=150 m")
    test_geometry_math(); r12.self_test()
    cases = cases_from(json.loads(args.evidence.read_text()))
    print(f"{len(cases)} rays: {sum(v=='neutral' for v in cases.values())} neutral",flush=True)
    wires,bvh,objects = r12.geometry(args.layout)
    if args.clearance:
        args.clearance.write_text(json.dumps(project_clearance(PLANES),sort_keys=True,indent=2)+"\n")
    with args.output.open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow("pair beta species MAturn heading_y_deg heading_z_deg rho_m phi_deg stratum outcome object x_m y_m z_m annulus_hits_radius_m".split())
        for row in run_cases(cases,wires,bvh,objects,args):
            writer.writerow(row)


if __name__ == "__main__":
    main()
