"""Measure twin generator reservations against the current Blender ship, in metres."""

import json
import sys
from itertools import combinations
from math import cos, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_exterior_integration import (
    X,
    basis,
    bounds,
    box,
    contact,
    layout,
    shadow,
    sleeve,
)
from probe_fore_drive import AZIMUTHS, nozzle
from probe_mission import OUT, tube, warm_view
from probe_robot_routes import guarded_clearance, point
from probe_robot_tow import guides

ROOT = OUT.parents[2]
SCENE = ROOT / "models/current/Orion.blend"
PLANT = json.loads((OUT / "generator-trade.json").read_text())["cases"]["antimatter"]
ROUTES = json.loads((OUT / "robot-routes.json").read_text())
RADIUS = 9.12
XC = 10.65
THICK = 0.06
GUARD = 0.05
BANKS = {"A": 75, "B": 255}
OFFSETS = (-46, -30, -14, 2, 18, 34, 50, 66)
TRIM = (-62, 82)


def indexed(parts):
    return [(p, layout.tree([p]), bounds(p)) for p in parts]


def existing():
    if Path(bpy.data.filepath).resolve() != SCENE:
        raise ValueError(f"Open {SCENE} before running this probe")
    parts = []
    for group in bpy.context.scene.collection.children:
        if group.name.startswith("08 "):
            continue  # Entire crew volume protected below.
        for o in group.objects:
            if o.type == "MESH":
                parts.append(
                    (
                        o.name,
                        [o.matrix_world @ v.co for v in o.data.vertices],
                        [tuple(f.vertices) for f in o.data.polygons],
                    )
                )
    if sum(name.startswith("Radiator fin") for name, *_ in parts) != 8:
        raise ValueError("Unexpected propulsion radiator geometry")
    extra = json.loads((OUT / "exterior-integration.json").read_text())
    locks = extra["opposed_pairs"]["near-axis"]
    parts += [sleeve("Deflector", extra["nose_selected"]["bounds_m"]), *guides(locks)]
    for lock in locks:
        az = lock["az_deg"]
        parts.append(box(f"Lock {az}", (10.9, 12.7), (1.45, 2.65), az, 1.2))
    for j, h in enumerate(ROUTES["trial_local_heads"]["heads"]):
        p = Vector(h["position"])
        name, vs, faces = box(
            f"Lock camera {j}", (-0.065, 0.065), (-0.065, 0.065), 0, 0.13
        )
        parts.append((name, [p + v for v in vs], faces))
    for tag, row in json.loads((OUT / "hot-return-fit.json").read_text())[
        "lines"
    ].items():
        pts = list(map(Vector, row["points"]))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            parts.append(tube(f"Brake {tag} {i}", a, b, 0.16))
    q = layout.shape(19.5, 115, 40, True, 0.001)
    guards = [
        q["keepout"],
        *q["guarded"],
        *(
            box(f"Robot exit {az}", (11.2, 12.4), (2.65, 10), az, 1.2)
            for az in (0, 180)
        ),
        *(nozzle(9.75, 6, 20, az)[1] for az in AZIMUTHS),
    ]
    return parts, guards


def module(label, x, r, az, pad=0):
    half = PLANT["length_m"] / 2 + pad
    return tube(
        label,
        point(x - half, r, az),
        point(x + half, r, az),
        PLANT["diameter_m"] / 2 + pad,
    )


def panels(length, pad=0):
    for bank, az in BANKS.items():
        for i, offset in enumerate(OFFSETS + TRIM):
            trim = offset in TRIM
            size = 6.8 if trim else length
            label = f"{bank} {'trim' if trim else 'panel'} {i+1:02}"
            part = box(
                label,
                (XC - size / 2 - pad, XC + size / 2 + pad),
                (RADIUS - THICK / 2 - pad, RADIUS + THICK / 2 + pad),
                az + offset,
                2 + 2 * pad,
            )
            yield part, az + offset, size, trim


def links(bank, az, pad=0):
    # Independent bracing to the spine. Manifolds reserve paired supply/return
    # inside each jacket, with stubs to the rear face of every panel.
    for i, x in enumerate((8.85, 11.15)):
        yield tube(
            f"{bank} foot {i}", point(x, 1.26, az), point(x, 4.35, az), 0.14 + pad
        )
    # Independent feeder corridors end just short of the habitat keep-out.
    bend = point(13.45, 4.4, az - 10)
    yield tube(f"{bank} bus 1", point(11.45, 5.25, az), bend + 0.02 * X, 0.07 + pad)
    yield tube(f"{bank} bus 2", bend - 0.02 * X, point(18.10, 4.4, az - 10), 0.07 + pad)
    for name, x, offsets in (("main", 9.55, OFFSETS), ("local", 10.45, TRIM)):

        def pipe(tag, p, q):
            u = (q - p).normalized()
            return tube(
                f"{bank} {name} {tag}",
                p - u * (0.015 + pad),
                q + u * (0.015 + pad),
                0.075 + pad,
            )

        def node(a):
            return point(x, 8.69, az + a)

        yield pipe("riser", point(x, 6.17, az), node(0))
        breaks = sorted(set(offsets) | {0} | set(range(-60, 61, 10)))
        for i, (a, b) in enumerate(zip(breaks, breaks[1:])):
            yield pipe(f"arc {i}", node(a), node(b))
        for i, a in enumerate(offsets):
            yield pipe(f"stub {i}", node(a), point(x, RADIUS - 0.02, az + a))


def assembly(length, pad=0):
    return [
        *(module(bank + " plant", 10, 5.25, az, pad) for bank, az in BANKS.items()),
        *(p for p, *_ in panels(length, pad)),
        *(p for bank, az in BANKS.items() for p in links(bank, az, pad)),
    ]


def check_fit(length, fixed):
    padded = assembly(length, GUARD)
    collisions = {}
    for p in padded:
        hits = [
            h
            for h in contact(p, fixed)
            if not ("foot" in p[0] and h.startswith("Axial "))
        ]
        if hits:
            collisions[p[0]] = hits
    for a, b in combinations(indexed(padded), 2):
        na, nb = a[0][0], b[0][0]
        if na[0] == nb[0]:
            # Designated joints on each circuit are checked separately.
            if na.split()[1] == nb.split()[1] and na.split()[1] in (
                "main",
                "local",
                "bus",
            ):
                continue
            if "plant" in na and ("foot" in nb or "riser" in nb or "bus 1" in nb):
                continue
            if "stub" in nb and ("panel" in na or "trim" in na):
                continue
        if contact(a[0], [b]):
            collisions.setdefault(na, []).append(nb)
    return collisions


def sky(tree, x, r, az, length, sign, n):
    radial, tangent = basis(az)
    normal = sign * radial
    visible = hot = 0
    for i in range(8):
        for j in range(4):
            p = (
                (x + length * ((i + 0.5) / 8 - 0.5)) * X
                + r * radial
                + (0.5 * j - 0.75) * tangent
            )
            for k in range(n):
                u = (k + 0.5) / n
                phi = k * 2.39996323 + i * 0.61 + j * 0.91 + az * 0.37
                d = sqrt(1 - u) * normal + sqrt(u) * (cos(phi) * X + sin(phi) * tangent)
                idx = tree[0].ray_cast(p, d)[2]
                if idx is None:
                    visible += 1
                elif tree[1][idx].startswith("Radiator fin"):
                    hot += 1
    return visible / (32 * n), hot / (32 * n)


def scene(parts):
    return layout.tree(parts), [name for name, _, faces in parts for _ in faces]


def measure(length, base, n):
    added = assembly(length)
    tree = scene(base + added)
    rows = []
    for part, angle, size, trim in panels(length):
        out, hot = sky(tree, XC, RADIUS + 0.031, angle, size, 1, n)
        back, _ = sky(tree, XC, RADIUS - 0.031, angle, size, -1, n)
        flux = (
            0.90
            * 0.92
            * 5.670374419e-8
            * ((320 if trim else 400) ** 4 - 200**4)
            * 0.925
            / 1000
        )
        rows.append(
            dict(
                name=part[0],
                azimuth_deg=angle,
                length_m=size,
                out=out,
                back=back,
                hot=hot,
                outward_kW=flux * size * 2 * out,
                both_kW=flux * size * 2 * (out + back),
            )
        )
    results = {}
    for bank in BANKS:
        main = [p for p in rows if p["name"].startswith(bank + " panel")]
        local = [p for p in rows if p["name"].startswith(bank + " trim")]
        results[bank] = dict(
            six_out_kW=sum(sorted(p["outward_kW"] for p in main)[:6]),
            six_both_kW=sum(sorted(p["both_kW"] for p in main)[:6]),
            one_trim_kW=min(p["outward_kW"] for p in local),
        )
    return dict(length_m=length, rays_per_face=n * 32, banks=results, panels=rows)


def interfaces(added, base):
    """Actual contacts, without guards. Require a path from every panel to its plant."""
    cores = [p for p in base if p[0].startswith("Axial ")]
    edges = {name: set() for name, *_ in added}
    feet = []
    for a, b in combinations(indexed(added + cores), 2):
        if not a[1].overlap(b[1]):
            continue
        u, v = a[0][0], b[0][0]
        if v.startswith("Axial "):
            feet.append(u)
        else:
            edges[u].add(v)
            edges[v].add(u)
    for bank in BANKS:
        root = bank + " plant"
        reached = {root}
        todo = [root]
        while todo:
            for n in edges[todo.pop()] - reached:
                todo.append(n)
                reached.add(n)
        assert all(n.startswith(bank) for n in reached)
        missing = [k for k in edges if k.startswith(bank) and k not in reached]
        if missing:
            raise ValueError(f"Unconnected {missing}")
    assert len(feet) == 4 and all("foot" in n for n in feet)
    return dict(foot_contacts=sorted(feet), parts_connected=len(edges))


def service(added):
    new = scene(added)
    clearance = min(
        guarded_clearance(list(map(Vector, e["xyz"])), new)["obstacle_radius_m"]
        for e in ROUTES["selected"]["edges"]
    )
    zones = next(
        q["service_layout"]
        for q in json.loads((OUT / "geometry.json").read_text())
        if q["diameter"] == 19.5
    )
    count = blocked = 0
    for group in zones.values():
        for h in group["sensors"]:
            p = Vector(h["position"])
            for index in h["pixels"]:
                d = Vector(group["targets"][int(index)]) - p
                count += 1
                blocked += new[0].ray_cast(p, d.normalized(), d.length)[0] is not None
    return dict(
        route_margin_m=clearance - 0.4, recorded_rays=count, blocked_by_new=blocked
    )


def alternatives(base, fixed):
    # First hits from the two tangential sides of each bay.
    rows = []
    for x, az in ((10, 75), (10, 255), (91, 12.5), (102, 192.5), (61, 75)):
        hits = contact(module("test", x, 5.25, az, GUARD), fixed)
        row = dict(x_m=x, az_deg=az, contacts=hits)
        if not hits:
            tree = scene(base)
            hot = 0
            for sign in (-1, 1):
                radial, tangent = basis(az)
                o = point(x, 5.25, az) + 1.01 * sign * tangent
                for i in range(4096):
                    a = i * 2.39996323
                    u = (i + 0.5) / 4096
                    d = sign * sqrt(1 - u) * tangent + sqrt(u) * (
                        cos(a) * X + sin(a) * radial
                    )
                    idx = tree[0].ray_cast(o, d)[2]
                    hot += idx is not None and tree[1][idx].startswith("Radiator fin")
            row["side_hot_fraction"] = hot / 8192
        rows.append(row)
    return rows


LENGTH = 5.6


def main():
    base, guards = existing()
    fixed = indexed(base + guards)
    added = assembly(LENGTH)
    clashes = check_fit(LENGTH, fixed)
    print("Clashes", clashes, flush=True)
    if clashes:
        raise ValueError("Generator clearance")
    results = dict(
        blender=bpy.app.version_string,
        source=str(SCENE.relative_to(ROOT)),
        obstacles=len(fixed),
        guard_m=GUARD,
        panel_radius_m=RADIUS,
        panel_center_x_m=XC,
        module_center_x_m=10,
        module_radius_station_m=5.25,
        bank_azimuth_deg=BANKS,
        module_separation_m=10.5,
        shadow_margin_m=min(map(shadow, assembly(LENGTH, GUARD))) - 0.15,
        clashes=clashes,
        interfaces=interfaces(added, base),
        service=service(added),
        alternatives=alternatives(base, fixed),
        warm_view=[warm_view(parts) for parts in (base, base + added)],
    )
    print(results, flush=True)
    if "--quick" in sys.argv:
        return
    q = layout.shape(19.5, 115, 40, True, 0.001)
    results["hot"] = [
        layout.sky(q, False, 18, 96, parts) for parts in (base, base + added)
    ]
    results["original"] = measure(4.2, base, 128)
    results["selected"] = measure(LENGTH, base, 256)
    results["coarse"] = measure(LENGTH, base, 64)["banks"]
    for bank, row in results["selected"]["banks"].items():
        assert row["six_out_kW"] > PLANT["main_loop_kW"]
        assert row["one_trim_kW"] > PLANT["local_losses_kW"]
        print(bank, row, flush=True)
    (OUT / "generator-fit.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
