"""Blender 5.2: measure the integrated split hull and render matched views."""

import sys, json
from pathlib import Path
from math import pi, hypot, cos, sin, sqrt
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_headers import layout, network, basis, X, tube, sleeve, reservations, ring
import ship_model as model

OUT = model.ROOT / "docs/evidence/mission"


def views(q, objects):
    tree = layout.tree(objects)
    results = {}
    # Coaxial service stations. All three populations inspect the same sockets.
    for count in (24, 36, 48):
        cameras = []
        targets = {}
        for zone, (name, x, r, n) in enumerate(
            [
                ("shield", 0.3, 7, 8),
                ("habitat", 30, 7.04, 8),
                ("tank", 60, q["axis"] + q["rr"] + 0.06, 12),
                ("fin", 87, q["R"](87), 8),
                ("drive", 111, 3.3, 8),
            ]
        ):
            origin = {"tank": 15, "fin": 35}.get(name, 0)
            for i in range(n):
                targets[f"{name}-{i}"] = x * X + r * basis(360 * i / n + origin)[0]
            m = {24: [4] * 5, 36: [6, 6, 8, 6, 6], 48: [8, 8, 12, 8, 8]}[count][zone]
            for i in range(m):
                radial = basis(360 * (i + 0.5) / m + origin)[0]
                offset = 2 if zone == 0 else -2 if zone == 4 else 0
                p = (x + offset) * X + (q["R"](x + offset) - 0.1) * radial
                cameras.append((p, (x * X - p).normalized(), i % 2))
        mapping = {}
        for key, t in targets.items():
            hits = {}
            for i, (p, axis, bus) in enumerate(cameras):
                d = t - p
                if (
                    d.normalized().dot(axis) < 0.5
                    or tree.ray_cast(p, d.normalized(), d.length - 0.01)[0] is not None
                ):
                    continue
                hits[i] = round(0.1 * 1920 / (3**0.5 * d.length), 2)
            good = [i for i, v in hits.items() if v >= 8]
            branches = [sum(cameras[i][2] == j for i in good) for j in (0, 1)]
            mapping[key] = dict(
                pixels=hits,
                blind=not good,
                second_lost_after_one=len(good) < 3,
                second_lost_after_bus=min(branches) < 2,
                by_bus=branches,
            )
        results[count] = mapping
    return results


def service_layout(q, objects):
    """Minimum passing population per zone among sampled symmetric rings."""
    tree = layout.tree(objects)
    result = {}
    for name, x, r, n, origin in (
        ("shield", 0.3, 7, 8, 0),
        ("habitat", 30, 7.04, 8, 0),
        ("tank", 60, q["axis"] + q["rr"] + 0.06, 12, 15),
        ("fin", 87, q["R"](87), 8, 35),
        ("drive", 111, 3.3, 8, 0),
    ):
        targets = []
        for i in range(n):
            u, v = basis(origin + i * 360 / n)
            # An accessible service latch on the side of each blade.
            targets.append(
                x * X + r * u + (0.15 * v - 0.15 * u if name == "fin" else 0 * u)
            )

        def trial(count, shift, dx, aim):
            sensors = []
            by_bus = [[0, 0] for t in targets]
            for i in range(count):
                angle = origin + 360 * (i + shift) / count
                u, v = basis(angle)
                station = x + dx
                p = station * X + (q["R"](station) - 0.095) * u
                # Reject camera heads touching hardware, including the guarded tank skin.
                if tree.find_nearest(p, 0.065)[0] is not None:
                    return
                axis = (x * X + aim * r * u - p).normalized()
                hits = {}
                for j, t in enumerate(targets):
                    d = t - p
                    pixels = 0.1 * 1920 / (sqrt(3) * d.length)
                    if pixels < 8 or d.normalized().dot(axis) < 0.5:
                        continue
                    if tree.ray_cast(p, d.normalized(), d.length - 0.01)[0] is not None:
                        continue
                    hits[j] = round(pixels, 2)
                    by_bus[j][i % 2] += 1
                sensors.append(
                    dict(bus=i % 2, position=list(p), axis=list(axis), pixels=hits)
                )
            if min(min(pair) for pair in by_bus) >= 2:
                return dict(
                    count=count,
                    by_bus=by_bus,
                    targets=list(map(list, targets)),
                    sensors=sensors,
                )

        offsets = {
            "shield": [1, 2, 4],
            "drive": [-0.5, -1, -2],
            "tank": [-1, -3, -6],
            "fin": [-1, -3, 1],
        }
        for count in range(4, 4 * n + 1, 2):
            for shift in (0, 0.25, 0.5, 0.75):
                for dx in offsets.get(name, [-1, -3, 1]):
                    for aim in (0, 1):
                        row = trial(count, shift, dx, aim)
                        if row:
                            break
                    if row:
                        break
                if row:
                    break
            if row:
                break
        result[name] = row
    # Recheck each credited ray against the other camera heads, modeled as spheres.
    heads = [
        Vector(sensor["position"])
        for row in result.values()
        if row
        for sensor in row["sensors"]
    ]
    for row in result.values():
        if not row:
            continue
        for sensor in row["sensors"]:
            p = Vector(sensor["position"])
            for j in list(sensor["pixels"]):
                d = Vector(row["targets"][j]) - p
                for other in heads:
                    if other == p:
                        continue
                    closest = p + d * max(
                        0, min(1, (other - p).dot(d) / d.length_squared)
                    )
                    if (other - closest).length < 0.065:
                        del sensor["pixels"][j]
                        row["by_bus"][j][sensor["bus"]] -= 1
                        break
    print(
        "Service layout",
        [(name, r and r["count"]) for name, r in result.items()],
        flush=True,
    )
    return result


def warm_view(parts):
    tree = layout.tree(parts)
    clear = 0
    for i in range(72):
        radial, tangent = basis(5 * i)
        for j in range(10):
            origin = (21 + 1.5 * (j + 0.5)) * X + 7.04 * radial
            for k in range(96):
                a = k * 2.39996323 + i * 0.73 + j * 0.37
                u = (k + 0.5) / 96
                direction = sqrt(1 - u) * radial + sqrt(u) * (
                    cos(a) * X + sin(a) * tangent
                )
                clear += tree.ray_cast(origin, direction, 10000.0)[0] is None
    return clear / (72 * 10 * 96)


def build(d):
    q = layout.shape(d, 115, 40, True, fin_inset=0.001 if d > 17 else 0)
    arms, feeds, engines, plumes, lengths, headers, _ = network(q, d)
    bounds = reservations(q["axis"] - q["rr"] - 0.05 - 1.92)
    bays = [sleeve(k, v) for k, v in bounds.items()]
    base = [q["nose"], q["keepout"], q["core"], *q["guarded"], *q["fins"]]
    members = [*layout.frame_members(), *arms, *feeds, *engines, *headers, *bays]
    extra = []
    interfaces = {}

    def add(part, *allowed):
        extra.append(part)
        interfaces[part[0]] = allowed

    add(sleeve("Warm panel", (21, 36, 7, 7.03)))
    for name, v, f in headers:
        if name.startswith("Tap"):
            a = sum(v[:48], Vector()) / 48
            b = sum(v[48:], Vector()) / 48
            add(tube("Valve " + name, a.lerp(b, 0.55), a.lerp(b, 0.75), 0.145), name)
    for i in range(12):
        radial, tangent = basis(15 + 30 * i)

        def p(x, r, off=0):
            return x * X + r * radial + off * tangent

        # The two pipes meet at an isolated Y outside the aft cell.
        radius = bounds["Partner"][3] + 0.075
        front = f"Working fluid {i+1:02d}A"
        rear = f"Working fluid {i+1:02d}B"
        add(
            tube(f"Port {i}", p(60.8, q["axis"]), p(61.1, radius), 0.04),
            front,
            f"Bypass {i}",
        )
        add(tube(f"Bypass {i}", p(61.07, radius), p(81, radius), 0.04), f"Collect {i}")
        add(
            tube(f"Collect {i}", p(80.99, q["axis"]), p(81, 2.01), 0.05),
            rear,
            f"Trunk {i}",
        )
        add(tube(f"Trunk {i}", p(81, 2.01), p(110.55, 2.01), 0.05), f"Injector {i}")
        add(tube(f"Injector {i}", p(110.55, 2), p(110.55, 2.3), 0.055), "Mount")
        add(tube(f"Feed pump {i}", p(89, 2.01), p(90, 2.01), 0.075), f"Trunk {i}")
        for side, x in [(front, 51), (rear, 71)]:
            add(
                tube(
                    "Saddle " + side,
                    p(x, radius - 0.1, 0.4),
                    p(x, q["axis"], 0.4),
                    0.09,
                ),
                side,
                "Partner",
                "Cartridges",
            )
    for az in (30, 120, 210, 300):
        r, t = basis(az)
        for anchor in (3, 13):
            add(
                tube(
                    f"Pin {az} {anchor}",
                    anchor * X + 1.2 * r - 0.28 * t,
                    anchor * X + 1.2 * r + 0.28 * t,
                    0.11,
                ),
                f"Arm {az} {anchor}",
                q["core"][0],
            )
        add(
            tube(
                f"Web {az}",
                110.65 * X + 0.8 * basis(az - 11)[0],
                110.65 * X + 2.3 * basis(az - 11)[0],
                0.10,
            ),
            "Mount",
            q["core"][0],
        )
        # Segregated channels in the annular service gap.
        for j, (name, start, end) in enumerate(
            [
                ("Partner forward", 44.95, 63.4),
                ("Partner aft", 80, 110.75),
                ("Cartridge aft", 62, 110.75),
            ]
        ):
            u = basis(az + (5, -6, 0)[j])[0]
            add(
                tube(f"{name} {az}", start * X + 2.01 * u, end * X + 2.01 * u, 0.04),
                f"{name} inlet {az}",
                f"{name} outlet {az}",
            )
            for x, tag, target in [
                (
                    end if j == 0 else start,
                    "inlet",
                    "Partner" if j < 2 else "Cartridges",
                ),
                (start if j == 0 else end, "outlet", "Mount"),
            ]:
                a = x * X + 2.01 * u
                b = (
                    x * X + 2.25 * u
                    if j or tag == "inlet"
                    else 44.95 * X + 3.4 * r - 0.45 * t
                )
                add(
                    tube(f"{name} {tag} {az}", a, b, 0.04),
                    target if j or tag == "inlet" else f"Source {az} 7",
                )
    # Four independent service penetrations outside the active warm panel.
    for j, (station, az) in enumerate(((20.75, 7), (36.5, 187))):
        radial, tangent = basis(az)
        for k in (-1, 1):
            center = station * X + 0.04 * k * tangent
            bore = tube(
                f"Feedthrough {j} {k}",
                center + 5.88 * radial,
                center + 6.32 * radial,
                0.012,
            )
            if not layout.tree([bore]).overlap(layout.tree([q["shell"]])):
                raise ValueError("missed pressure shell")
            add(bore, q["keepout"][0])
    # Each bank has its own annular double-pipe header and four fin-root connections.
    fins = [part[0] for part in q["fins"]]
    for bank, x in enumerate((108.4, 109.3)):
        add(ring(f"Hot header {bank}", x, 2.4), *fins)
        for i in range(bank, 8, 2):
            r, _ = basis(35 + 45 * i)
            add(
                tube(f"Hot link {i}", x * X + 2 * r, x * X + 2.42 * r, 0.04),
                f"Hot header {bank}",
                fins[i],
                f"Coolant {i}",
                *([f"Pump {i}"] if bank else []),
            )
    for j, (station, az) in enumerate(((22, 50), (35, 230))):
        radial, _ = basis(az)
        add(
            tube(
                f"Warm pump {j}",
                station * X + 6.65 * radial,
                station * X + 7.01 * radial,
                0.13,
            ),
            "Warm panel",
        )
    for i in range(8):
        r, t = basis(35 + 45 * i)
        add(
            tube(f"Coolant {i}", 81.2 * X + 1.98 * r, 110 * X + 1.98 * r, 0.036),
            f"Radiator fin {i+1}",
            f"Pump {i}",
        )
        add(
            tube(f"Pump {i}", 109 * X + 2.06 * r, 109.6 * X + 2.06 * r, 0.09),
            q["core"][0],
            f"Radiator fin {i+1}",
        )
    all_parts = base + members + plumes + extra
    trees = {s[0]: layout.tree([s]) for s in all_parts}
    collisions = []
    for i, (a, *_) in enumerate(extra):
        for b, *_ in base + members + plumes + extra[:i]:
            if b in interfaces[a] or a in interfaces.get(b, ()):
                continue
            if trees[a].overlap(trees[b]):
                collisions.append((a, b))
    disconnected = [
        a
        for a, allowed in interfaces.items()
        if allowed and not any(trees[a].overlap(trees[b]) for b in allowed)
    ]
    for a, allowed in interfaces.items():
        for b in allowed:
            if a.startswith(("Saddle", "Pump")):
                continue
            if not trees[a].overlap(trees[b]):
                disconnected.append((a, b))
    sky = layout.sky(q, False, 18, 96, members + extra)
    report = dict(
        diameter=d,
        capacity=q["vol"],
        sky=sky,
        collisions=collisions,
        disconnected=disconnected,
        residual_m=d / 2 * cos(pi / 96)
        - max(
            hypot(v.y, v.z) + layout.TA * v.x for _, verts, _ in extra for v in verts
        ),
        warm_view=warm_view(base + members + extra),
        camera=views(q, base + members + extra),
        service_layout=(
            service_layout(q, base + members + extra + plumes) if d == 19.5 else {}
        ),
    )
    print(d, len(collisions), collisions[:10], report["residual_m"], flush=True)
    return report, q, members + extra


def render(q, parts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.world = bpy.data.worlds.new("Slate")
    scene.world.color = (0.012, 0.022, 0.04)
    sh = scene.display.shading
    sh.background_type = "WORLD"
    sh.color_type = "OBJECT"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    cam = bpy.data.objects.new("Review", bpy.data.cameras.new("Review"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 122
    cam.location = (12, -130, 65)
    cam.rotation_euler = (57 * X - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 30
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    hide = []
    for items, color in [
        ([q["nose"], q["shell"]], (0.75, 0.79, 0.84)),
        (q["tanks"], (0.08, 0.46, 0.56)),
        (q["fins"], (0.72, 0.32, 0.1)),
        ([q["core"]], (0.2, 0.25, 0.3)),
        (parts, (0.96, 0.6, 0.16)),
    ]:
        for name, v, f in items:
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(v, [], f)
            obj = bpy.data.objects.new(name, mesh)
            obj.color = (*color, 1)
            scene.collection.objects.link(obj)
            if (
                name == "Warm panel"
                or name == q["shell"][0]
                or (
                    name.startswith(("Working", "Radiator")) and sum(x.y for x in v) < 0
                )
            ):
                hide.append(obj)
    with bpy.data.libraries.load(
        str(model.ROOT / "models/habitat-h2/Orion-H2-20cm.blend")
    ) as (src, dst):
        dst.collections = [
            n
            for n in src.collections
            if n.startswith(tuple("D" + str(i) for i in range(1, 7)))
        ]
    for col in dst.collections:
        scene.collection.children.link(col)
    if len(dst.collections) != 6:
        raise ValueError("missing H2 deck collection")
    modes = ["exterior", "cutaway", "interior"]
    if "--film" in sys.argv:
        modes.append("orbit")
    for mode in modes:
        if mode == "orbit":
            sys.path.insert(0, str(model.ROOT))
            from film.geometry.mission import plate

            for obj in list(scene.collection.objects):
                obj.hide_render = False
            for col in dst.collections:
                col.hide_render = True
            plate(scene, cam, model.ROOT)
        if mode == "cutaway":
            for o in hide:
                o.hide_render = True
            for col in dst.collections:
                for obj in list(col.all_objects):
                    if obj.location.y < -0.3:
                        obj.hide_render = True
                        obj.hide_viewport = True
        if mode == "interior":
            cam.location = (24, -42, 6)
            cam.rotation_euler = (
                (29.5 * X - cam.location).to_track_quat("-Z", "Y").to_euler()
            )
            cam.data.ortho_scale = 32
            for obj in list(scene.collection.objects):
                if obj != cam:
                    obj.hide_render = True
            sh.color_type = "MATERIAL"
        scene.render.use_stamp = True
        for prop in scene.render.bl_rna.properties:
            if prop.identifier.startswith("use_stamp_"):
                setattr(scene.render, prop.identifier, False)
        scene.render.use_stamp_note = True
        scene.render.stamp_font_size = 23
        scene.render.stamp_note_text = f'ORION     /     {mode.upper()}     /     Ø{q["D"]} × 115 m     /     SERVICE ENVELOPES'
        scene.render.filepath = str(OUT / f'{mode}-{q["D"]}.png')
        bpy.ops.render.render(write_still=True)
    if "--save" in sys.argv:
        bpy.ops.wm.save_as_mainfile(
            filepath=str(OUT / f'mission-{q["D"]}.blend'), compress=True
        )


if __name__ == "__main__":
    rows = []
    for d in (17, 19, 19.5):
        row, q, parts = build(d)
        rows.append(row)
        if d >= 19:
            render(q, parts)
    (OUT / "geometry.json").write_text(json.dumps(rows, indent=1) + "\n")
