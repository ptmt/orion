"""Orion R1.1: static field particle tracing against the actual R0 Blender mesh.

blender -b models/shield-r0/Orion-Shield-R0.blend -t 1 --python-exit-code 1 \
    -P tools/trace_r1.py -- --output /tmp/orion-r1.csv
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np

C = 299792458.0
E = 1.602176634e-19
MP = 1.67262192369e-27
# kg; approximate 4He nuclear mass, electron mass included for He+.
M_ALPHA = 6.6446573357e-27
M_E = 9.1093837015e-31
SPECIES = {"H0": (MP, 0), "He0": (M_ALPHA, 0), "H+": (MP, 1),
           "He+": (M_ALPHA + M_E, 1), "He2+": (M_ALPHA, 2)}
X_PAYLOAD, R_PAYLOAD = 22.0, 3.0
BETAS = (0.5, 0.9)
CURRENTS = (0.0, 10.0, 30.0, 100.0)
PATH_BUDGET_AFTER_ORIGIN = 180.0


def q_over_p(species, beta):
    mass, z = SPECIES[species]
    return z * E * math.sqrt(1 - beta**2) / (mass * C * beta)


def segments(paths):
    a = np.concatenate(paths).astype(float)
    b = np.concatenate([np.roll(path, -1, axis=0) for path in paths]).astype(float)
    return a, b


def field(p, wires):
    """Vacuum tesla per ampere-turn. Exact straight-segment integral."""
    a, b = wires[:2]
    u, v = p[:, None, :] - a, p[:, None, :] - b
    la = np.sqrt(np.sum(u * u, axis=-1))
    lb = np.sqrt(np.sum(v * v, axis=-1))
    ll = la * lb
    den = ll * (ll + np.sum(u * v, axis=-1))
    if np.any(den <= 0):
        raise ValueError("Singular filament sample; rerun with a smaller step")
    factor = (la + lb) / den
    if len(wires) == 3:
        factor *= wires[2]  # weights for superposed fixed-current coils
    return 1e-7 * np.sum(np.cross(u, v) * factor[..., None], axis=1)


def advance(p, u, ds, strength, field_at):
    """RK4 in path length s. u is the direction of motion, not dx/ds."""
    k1 = np.cross(u, field_at(p)) * strength
    u2 = u + 0.5 * ds * k1
    k2 = np.cross(u2, field_at(p + 0.5 * ds * u)) * strength
    u3 = u + 0.5 * ds * k2
    k3 = np.cross(u3, field_at(p + 0.5 * ds * u2)) * strength
    u4 = u + ds * k3
    k4 = np.cross(u4, field_at(p + ds * u3)) * strength
    pos = p + ds / 6 * (u + 2 * u2 + 2 * u3 + u4)
    d = u + ds / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return pos, d / np.linalg.norm(d, axis=1)[:, None]


def self_test():
    p, u = np.zeros((1, 3)), np.array([[1.0, 0, 0]])
    b = lambda x: np.broadcast_to([0, 0, 2.0], x.shape)
    p0, u0 = advance(p, u, .4, np.zeros((1, 1)), b)
    np.testing.assert_allclose(p0, [[.4, 0, 0]], atol=1e-15)
    np.testing.assert_allclose(u0, u)
    for _ in range(100):
        p, u = advance(p, u, .01, np.ones((1, 1)), b)
    np.testing.assert_allclose(p[0], [math.sin(2)/2, (math.cos(2)-1)/2, 0], atol=1e-8)
    np.testing.assert_allclose(u[0], [math.cos(2), -math.sin(2), 0], atol=1e-8)
    t = np.linspace(0, 2*math.pi, 512, endpoint=False)
    circle = np.c_[np.cos(t), np.sin(t), np.zeros_like(t)]
    np.testing.assert_allclose(field(np.zeros((1, 3)), segments([circle])),
                               [[0, 0, 2*math.pi*1e-7]], rtol=2e-5, atol=1e-15)
    assert q_over_p("H0", .9) == q_over_p("He0", .5) == 0
    assert q_over_p("He+", .9) < q_over_p("He2+", .9) < q_over_p("H+", .9)


def blender_inputs():
    import bpy
    from mathutils.bvhtree import BVHTree
    wires = {}
    for pair in "ABCD":
        paths = []
        for side in ("upper", "lower"):
            o = bpy.data.objects[f"{pair} {side} / racetrack cryostat flange"]
            paths.append(np.array([tuple(o.matrix_world @ p.co.xyz)
                                   for p in o.data.splines[0].points]))
        wires[pair] = segments(paths)

    # Evaluated geometry for hardware collections 01–08. Omit the
    # volume-reference hoop, reference markers, cameras and lighting.
    vertices, triangles, labels = [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for col in bpy.context.scene.collection.children:
        prefix = col.name.split(" ")[0]
        if prefix not in {f"{i:02}" for i in range(1, 9)}:
            continue
        for obj in col.objects:
            if obj.type not in {"CURVE", "MESH"}:
                continue
            o = obj.evaluated_get(dg)
            mesh = o.to_mesh()
            try:
                mesh.calc_loop_triangles()
                offset = len(vertices)
                vertices.extend(tuple(o.matrix_world @ v.co) for v in mesh.vertices)
                for tri in mesh.loop_triangles:
                    triangles.append(tuple(i + offset for i in tri.vertices))
                    labels.append((prefix, obj.name))
            finally:
                o.to_mesh_clear()
    assert triangles and wires
    return wires, BVHTree.FromPolygons(vertices, triangles, all_triangles=True), labels


def verify_against_r0(wires):
    reference = Path(__file__).with_name("field-probe.json")
    data = json.loads(reference.read_text())
    x = np.arange(-80, -4.62 + .00001, .02)
    p = np.c_[x, np.zeros((len(x), 2))]
    def metrics(zz, zero):
        return [zz[-1], zero, np.sum(.5 * (zz[:-1] + zz[1:]) * np.diff(x))]

    def legacy(points, w):
        a, b = w
        terms = np.zeros(len(points))
        for t in (1/6, .5, 5/6):
            rr = points[:, None, :] - (a + t*(b-a))
            terms += 1e-7 * np.sum(
                np.cross((b-a)/3, rr)[:, :, 2] / np.linalg.norm(rr, axis=-1)**3, axis=1)
        return terms

    zero = np.zeros((1, 3))
    for pair, w in wires.items():
        expect = list(data[pair].values())
        np.testing.assert_allclose(metrics(legacy(p, w), legacy(zero, w)[0]),
                                   expect, rtol=1e-7, atol=1e-16)
        vals = metrics(field(p, w)[:, 2], field(zero, w)[0, 2])
        print(f"{pair}: exact segment Bz nose, Bz x=0, integral = " +
              " ".join(f"{z*1e9:.6f}" for z in vals), flush=True)


def trace(pair, wires, bvh, objects, ds, start, *, sample=None,
          initialize=None, upstream=None, after_origin=PATH_BUDGET_AFTER_ORIGIN,
          observer=None, contact_observer=None):
    from mathutils import Vector
    yz = [("center", 0.0, 0.0)]
    for radius in (1.5, 2.95):
        for k in range(8):
            angle = k * math.pi / 4
            yz.append((f"r{radius}-{k}", radius*math.cos(angle), radius*math.sin(angle)))
    cases = sample if sample is not None else [(beta, species, ma, ray, y, z)
             for beta in BETAS for species in SPECIES for ma in CURRENTS
             for ray, y, z in yz if (ma == 0 or SPECIES[species][1])]
    p = np.array([[start, y, z] for _, _, _, _, y, z in cases])
    u = np.zeros_like(p)
    u[:, 0] = 1
    strength = np.array([[q_over_p(sp, be) * ma * 1e6] for be, sp, ma, *_ in cases])
    if initialize is not None:
        p, u = initialize(cases, start, strength, wires)
    if upstream is None:
        upstream = start
    active = np.arange(len(cases))
    traveled = np.zeros(len(cases))
    budget = abs(start) + after_origin
    out = [None] * len(cases)
    if observer is not None:
        for i in active:
            observer(i, p[i])

    def settle(i, outcome, obj, p1):
        out[i] = (outcome, obj, *[round(float(x), 6) for x in p1])
        if observer is not None:
            observer(i, p1)

    for _ in range(math.ceil(budget / ds) + 1):
        if not len(active):
            break
        # Grow the arclength step only well ahead of all modeled hardware.
        x = p[active, 0]
        step = ds * np.where(x < -80, 16, np.where(x < -40, 8, np.where(x < -20, 4, 1)))
        step = np.minimum(step, budget - traveled[active])
        q, v = p[active] + step[:, None]*u[active], u[active].copy()
        moving = strength[active, 0] != 0
        if moving.any():
            a = active[moving]
            q[moving], v[moving] = advance(p[a], u[a], step[moving, None], strength[a],
                                            lambda x: field(x, wires))
        keep = []
        for j, i in enumerate(active):
            origin = p[i]
            target = q[j]
            direction = target - origin
            dx = direction[0]
            boundary = None
            if target[0] >= X_PAYLOAD:
                boundary = (X_PAYLOAD, "payload")
            elif origin[0] >= upstream > target[0] and dx < 0:
                boundary = (upstream, "upstream")
            if boundary:
                direction = direction * ((boundary[0] - origin[0]) / dx)
            distance = np.linalg.norm(direction)
            if distance and max(origin[0], (origin + direction)[0]) >= -5:
                loc, normal, face, _ = bvh.ray_cast(Vector(origin), Vector(direction/distance), distance)
                if face is not None:
                    prefix, name = objects[face]
                    kind = {"01": "front", "02": "interceptor", "03": "catcher",
                            "04": "support"}.get(prefix, "magnet_hardware")
                    if contact_observer is not None:
                        contact_observer(i, loc, direction / distance, normal, face)
                    settle(i, kind, name, loc)
                    continue
            if boundary:
                endpoint = origin + direction
                kind = boundary[1]
                if kind == "payload":
                    kind = ("protected_plane_crossing" if np.linalg.norm(endpoint[1:]) <= R_PAYLOAD
                            else "outside_at_payload_plane")
                settle(i, kind, "", endpoint)
            else:
                p[i], u[i] = q[j], v[j]
                if observer is not None:
                    observer(i, p[i])
                traveled[i] += step[j]
                if budget - traveled[i] > 1e-8:
                    keep.append(i)
                else:
                    settle(i, "unresolved", "", p[i])
        active = np.array(keep, dtype=int)
    for i in active:
        settle(i, "unresolved", "", p[i])
    return [(pair, *c[:4], *r) for c, r in zip(cases, out)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("r1-trajectories.csv"))
    parser.add_argument("--step", type=float, default=.25)
    parser.add_argument("--start", type=float, default=-320)
    parser.add_argument("--pairs", default="ABCD")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    if not (0 < args.step <= .5 and args.start < -5
            and set(args.pairs) <= set("ABCD") and len(set(args.pairs)) == len(args.pairs)):
        parser.error("Expected step in (0, 0.5], start < -5 and distinct pair letters A–D")
    self_test()
    if args.self_test:
        print("Analytic zero-field, uniform field and circular-filament checks passed")
        return
    wires, bvh, labels = blender_inputs()
    verify_against_r0(wires)
    rows = []
    for pair in args.pairs:
        batch = trace(pair, wires[pair], bvh, labels, args.step, args.start)
        rows.extend(batch)
        print(f"{pair}: {len(batch)} trajectories", flush=True)
    with args.output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("pair beta species MAturn ray outcome object x_m y_m z_m".split())
        writer.writerows(rows)


if __name__ == "__main__":
    main()
