"""Film a ground fit check and a separate survey in the Orion assembly hall."""

import sys
from pathlib import Path
from math import cos, sin, pi, tau

import bpy
import bmesh
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cast"), str(HERE.parent / "emergency")]
from plan import spans
from look import setup, R
from set11 import (
    scene as s,
    stage,
    smooth,
    dolly,
    obj,
    key,
    solid,
    tube,
    paint,
    text,
    light,
    wire,
    X,
    Y,
)

OUT = R / "voyage26"
OUT.mkdir(exist_ok=True)
unit = next(
    k
    for k in ("table", "survey", "driver")
    if bpy.data.filepath.endswith(
        {"table": "shield.blend", "survey": "wave.blend", "driver": "sector.blend"}[k]
    )
)
proof = stage.args.proof
setup(s, bool(proof), True)
if proof:
    s.cycles.device = "CPU"
    s.render.threads_mode = "FIXED"
    s.render.threads = 5
s.render.motion_blur_shutter = 0.32
s.render.use_motion_blur = True
s.cycles.samples = 4 if proof else (10 if unit == "driver" else 8)
s.render.use_compositing = False
s.frame_start = 1
s.frame_end = list(spans(unit))[-1][2]
s.view_settings.exposure = -0.4
O = s.objects
CENTER = Vector((13, 0, 1.65))
TURN = Matrix.Rotation(pi / 2, 4, "Y")


def driver():
    # Keep the original axis, work lights and lens together in bench coordinates.
    bench = obj("Face up", None, CENTER - TURN @ Vector((6, 0, 11.35)), rot=X)
    for o in list(O):
        if o.name.startswith(("Adjacent fastener", "Task light")) or o.name in {
            "Shield",
            "Torque carriage",
            "Fastener",
            "A07 | outer mounting hole",
            "Raking work strip",
            "Seat and release",
        }:
            o.parent = bench
        elif o.name.startswith(("Tower", "Decks", "Platform lamp", "Slings", "Saddle")):
            o.hide_render = True
    s.camera = O["Seat and release"]
    s.timeline_markers.new("Torque", frame=1).camera = s.camera
    s.view_settings.exposure = -1.05
    for f in range(1, 85):
        s.frame_set(f)
        bolt = O["Fastener"]
        assert (
            abs(
                bolt.matrix_world.translation.z
                - (CENTER.z + 0.106 + 0.0035 * (1 - bolt.rotation_euler.x / tau))
            )
            < 2e-6
        )
        assert abs(bolt.rotation_euler.x - O["Drive"].rotation_euler.x) < 1e-5


def expose():
    s.frame_set(1)
    if proof:
        for i in proof:
            s.frame_set(i)
            print(i, s.camera.name, flush=True)
            s.render.filepath = str(OUT / "proofs" / f"{unit}-{i:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        s.render.filepath = str(OUT / unit / "####")
        bpy.ops.wm.save_as_mainfile(
            filepath=str(OUT / (unit + ".blend")), compress=True
        )
        if not stage.args.save_only:
            bpy.ops.render.render(animation=True)


gold = paint("Crane enamel", (0.56, 0.174, 0.008), 0.23, 0.32, 19)
slate = paint("Graphite tooling", (0.039, 0.057, 0.074), 0.67, 0.35, 55)
steel = paint("Turned steel", (0.42, 0.49, 0.56), 0.85, 0.25, 92)
ink = paint("Black rubber", (0.009, 0.014, 0.017), 0.06, 0.57)
white = paint("Inspection paint", (0.91, 0.79, 0.51), 0.12, 0.44)
green = paint("Indicator", (0.12, 0.93, 0.69), glow=3)
lamp = paint("Work light", (0.73, 0.88, 1), glow=7)


def view(name, mm, stop, start, end):
    a, b, _ = next((a, b, label) for k, a, b, label in spans(unit) if k == name)
    dolly(
        name,
        mm,
        stop,
        [
            (f, p, t, focus[0] if focus else t)
            for f, (p, t, *focus) in [(a, start), (b, end)]
        ],
    )


def brace(parent, mat, p, q, r):
    a, b = Vector(p), Vector(q)
    return tube(
        parent,
        mat,
        (a + b) * 0.5,
        r,
        (b - a).length,
        (b - a).to_track_quat("Z", "Y").to_euler(),
        12,
    )


def tooling():
    # Screw jacks at three radii carry the backing plate clear of the floor.
    for r, n in [(2.6, 8), (5.5, 16), (9.42, 32)]:
        for i in range(n):
            angle = tau * i / n
            base = obj(
                "Levelling stand",
                None,
                (CENTER.x + r * cos(angle), r * sin(angle), 0),
                rot=(0, 0, angle),
            )
            for z, w, d, h, mat in [
                (0.05, 0.71, 0.64, 0.10, slate),
                (0.54, 0.28, 0.32, 0.94, gold),
                (1, 0.46, 0.44, 0.10, gold),
                (1.35, 0.67, 0.68, 0.16, slate),
            ]:
                solid(base, mat, (0, 0, z), (w, d, h), 0.012)
            tube(base, steel, (0, 0, 1.15), 0.103, 0.28)
            tube(base, slate, (0, 0, 1.12), 0.173, 0.096, n=6)
            if r > 9:
                solid(base, gold, (0, 0, 1.18), (0.22, 1.96, 0.21), 0.008)
                for side in [-1, 1]:
                    brace(base, slate, (0, 0, 0.24), (0, side * 0.88, 1.1), 0.053)
    for y in [-10.8, 10.8]:
        solid(None, gold, (13, y, 0.002), (21, 0.105, 0.004))
        for x in range(3, 25, 3):
            tube(None, slate, (x, y, 0.06), 0.2, 0.12)
            tube(None, gold, (x, y, 0.58), 0.048, 1.04)
            for z in [0.84, 1.06]:
                tube(None, ink, (x, y, z), 0.05, 0.08)
            if x < 24:
                wire(
                    None, gold, [[(x, y, 1), (x + 1.5, y, 0.58), (x + 3, y, 1)]], 0.018
                )


def isolate():
    # Ring A has 8 sectors. Each has three loops of 26 vertices in factory.py.
    plates = O["Shield sectors"]
    moving = plates.copy()
    moving.data = plates.data.copy()
    s.collection.objects.link(moving)
    moving.name = "A07 | flight face"
    for mesh in (plates, moving, O["Sector bolts"]):
        bm = bmesh.new()
        bm.from_mesh(mesh.data)
        if mesh == O["Sector bolts"]:
            # Remove entire proxy screw islands inside A07, including their caps.
            remove = [v for v in bm.verts if 0 < v.co.y < -v.co.z and v.co.length < 3.3]
        else:
            remove = [
                v for v in bm.verts if (6 * 78 <= v.index < 7 * 78) == (mesh == plates)
            ]
        bmesh.ops.delete(bm, geom=remove, context="VERTS")
        if mesh == moving:
            assert len(bm.verts) == 78
            bmesh.ops.contextual_create(
                bm, geom=[v for v in bm.verts if abs(v.co.x) < 0.001]
            )
        bm.to_mesh(mesh.data)
        bm.free()
    moving.data.materials.append(slate)
    for face in moving.data.polygons:
        if abs(face.normal.x) < 0.2:
            face.material_index = 1
    return moving


def hoist():
    face = CENTER.z + 0.1
    # The spreader follows the radial centreline. Four feet grip the face.
    a = -pi / 8
    lift = obj(
        "Lifting frame",
        None,
        (CENTER.x - 2.22 * cos(a), -2.22 * sin(a), face),
        rot=(0, 0, a),
    )
    solid(lift, gold, (0, 0, 0.49), (1.91, 0.24, 0.25), 0.018)
    solid(lift, slate, (0, 0, 0.627), (1.56, 0.185, 0.045), 0.009)
    for x, w in [(-0.68, 0.64), (0.66, 0.34)]:
        solid(lift, gold, (x, 0, 0.33), (0.21, 2 * w + 0.22, 0.15), 0.012)
        for side in [-1, 1]:
            y = w * side
            for z, r, h, mat in [
                (0.017, 0.132, 0.034, ink),
                (0.054, 0.114, 0.044, steel),
                (0.092, 0.083, 0.045, slate),
                (0.191, 0.044, 0.18, steel),
                (0.435, 0.069, 0.061, slate),
            ]:
                tube(lift, mat, (x, y, z), r, h, bevel=0.004)
            wire(
                lift,
                ink,
                [
                    [
                        (x, y, 0.127),
                        (x + 0.19, y, 0.21),
                        (x + 0.17, y, 0.50),
                        (x, 0, 0.55),
                    ]
                ],
                0.017,
            )
        solid(lift, slate, (x, 0, 0.71), (0.19, 0.16, 0.18), 0.016)
        tube(lift, steel, (x, 0, 0.766), 0.052, 0.24, Y, bevel=0.005)
        brace(lift, slate, (x, 0, 0.766), (0, 0, 1.59), 0.022)
    solid(lift, gold, (0, 0, 1.7), (0.42, 0.27, 0.39), 0.057)
    tube(lift, slate, (0, 0, 1.72), 0.135, 0.3, Y, bevel=0.012)
    tube(lift, steel, (0, 0, 1.72), 0.064, 0.32, Y, bevel=0.005)
    for side in [-1, 1]:
        tube(lift, slate, (side * 0.135, 0, 11.38), 0.017, 19.1)
        solid(lift, slate, (side * 0.72, -0.122, 0.49), (0.35, 0.008, 0.18), 0.002)
        for dx in [-0.11, 0, 0.11]:
            solid(
                lift,
                gold,
                (side * 0.72 + dx, -0.128, 0.49),
                (0.058, 0.006, 0.173),
                0,
                (0, 0.38, 0),
            )
    text(lift, ink, (0, -0.124, 0.49), "ORION   /   A07", 0.112)
    solid(lift, green, (0.87, -0.128, 0.49), (0.023, 0.011, 0.11))
    light(
        "Inspection strip",
        (-0.2, -0.18, 0.32),
        (-0.2, -0.47, 0),
        12,
        (0.63, 0.8, 1),
        0.91,
        0.065,
        lift,
    )
    O["Bridge"].location.x += lift.location.x - 6.1
    O["Trolley"].location += Vector((lift.location.x - 6.1, lift.location.y, 0))
    return lift


def table():
    for o in list(O):
        if o.name.startswith(
            ("Tower", "Slings", "Platform lamp", "Decks", "Saddle", "Haze")
        ):
            o.hide_render = True
        if o.type == "ARMATURE" and o.location.z > 3:
            for part in o.children_recursive:
                part.hide_render = True
    # The focus is the isolated sector, before the crew comes to the survey stand.
    for part in O["Crew Mara"].children_recursive:
        part.hide_render = True
    O["Shield"].location = CENTER
    O["Shield"].rotation_euler = X
    tooling()
    plate = isolate()
    lift = hoist()
    face = CENTER.z + 0.1
    # A06 is fixed. Both ID marks land in the same positions as the macro set.
    root = obj("A07 labels", None, CENTER)
    carrier = obj("Annular seat", None, CENTER)
    for sign, label in [(-1, "A06"), (1, "A07")]:
        parent = root if sign == 1 else carrier
        text(
            parent, white, (-3.052, sign * 0.16, 0.10034), label, 0.025, (0, 0, -pi / 2)
        )
        solid(parent, white, (-3.07, sign * 0.16, 0.10034), (0.002, 0.075, 0.0005))
    # Cut the clearance bore at the near corner, including the underside.
    x, y = -3.13 * cos(0.16 / 3.13), 3.13 * sin(0.16 / 3.13)
    cutter = tube(root, ink, (x, y, 0.05), 0.016, 0.14)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    bore = plate.modifiers.new("M30 clearance", "BOOLEAN")
    bore.object = cutter
    bore.operation = "DIFFERENCE"
    tube(carrier, steel, (x, -y, 0.103), 0.039, 0.006, bevel=0.0005)
    tube(carrier, steel, (x, -y, 0.115), 0.026, 0.018, n=6, bevel=0.001)
    tube(carrier, steel, (x, y, 0.0001), 0.066, 0.0002)
    tube(carrier, ink, (x, y, 0.0003), 0.014, 0.0003)
    for d in [1.12, 1.52, 1.92, 2.32, 2.72, 3.04]:
        for da in [-0.19, 0, 0.19]:
            a = -pi / 8 + da
            tube(carrier, slate, (-d * cos(a), -d * sin(a), 0.0001), 0.078, 0.0002)
            tube(carrier, steel, (-d * cos(a), -d * sin(a), 0.00027), 0.052, 0.00014)
    light("High north window", (12, 13, 13), (13, 0, 1.6), 7400, (0.54, 0.73, 1), 15, 4)
    light("Warm return", (21, -7, 7), (10, 0, 1.7), 2800, (1, 0.69, 0.38), 10, 2)
    light("Long task lamp", (10, -2, 4.7), (10, 1, 1.7), 190, (0.77, 0.86, 1), 4, 0.22)
    s.view_settings.exposure = -1.24
    for f in range(1, s.frame_end + 1):
        gap = 1.76 * (1 - smooth(5, 216, f))
        key(plate, f, location=(-gap, 0, 0))
        key(lift, f, location=(lift.location.x, lift.location.y, face + gap))
        key(root, f, location=CENTER + Vector((0, 0, gap)))
    view(
        "hall",
        26,
        6,
        ((-16, -14, 18.3), (11.3, 0, 2.15)),
        ((-12, -15.8, 16.3), (11.8, 0, 1.75)),
    )
    view(
        "pickup",
        43,
        4.5,
        ((9, -3.45, 3.89), (10.95, 0.78, 3.08)),
        ((10.12, -3.19, 3.36), (10.96, 0.79, 2.70)),
    )
    view(
        "register",
        39,
        6,
        ((7.82, -0.84, 2.79), (10.38, 0.83, 2.04)),
        ((8.54, -1, 2.34), (10.35, 0.72, 1.88)),
    )
    view(
        "flush",
        49,
        10,
        ((9.22, -0.48, 2.39), (9.915, 0.014, 1.8)),
        ((9.26, -0.37, 2.25), (9.908, 0, 1.76)),
    )


def stand():
    # The low saddle bears the rim. Paired locked struts restrain the carrier
    # against tipping out of plane during the second setup.
    O["Slings"].hide_render = True
    for side in [-1, 1]:
        y = side * 8.15
        solid(None, slate, (9.35, y, 0.16), (7, 1.3, 0.32), 0.04)
        for z in [6.8, 15.9]:
            solid(None, gold, (6.43, y, z), (0.46, 1.06, 1.3), 0.06)
            brace(None, gold, (6.52, y, z), (11.8, y, 0.29), 0.24)
            brace(None, slate, (6.57, y, z), (7.13, y, z - 1.6), 0.32)
        brace(None, gold, (7.3, y, 0.18), (7.3, y, 13.7), 0.20)
        for i in range(8):
            a = (i + 0.5) * pi / 8
            mount = obj(
                "Survey nest", None, (5.898, side * 9.3 * sin(a), 11.35 + 9.3 * cos(a))
            )
            tube(mount, ink, (-0.005, 0, 0), 0.122, 0.01, X)
            tube(mount, white, (-0.012, 0, 0), 0.093, 0.006, X)
            tube(mount, slate, (-0.018, 0, 0), 0.055, 0.009, X)
            tube(mount, steel, (-0.036, 0, 0), 0.031, 0.04, X)


def tracker():
    # A two-axis head on the existing tripod. The pupil pitches toward the rim.
    head = obj("Tracker head", None, (-0.5, -6.2, 1.66))
    for side in [-1, 1]:
        solid(None, gold, (-0.5, -6.2 + side * 0.132, 1.59), (0.19, 0.035, 0.28), 0.012)
        tube(
            None, slate, (-0.5, -6.2 + side * 0.16, 1.66), 0.058, 0.033, Y, bevel=0.004
        )
    solid(head, slate, (0, 0, 0), (0.24, 0.22, 0.21), 0.029)
    glass = paint("Lens blue", (0.01, 0.08, 0.15), 0.62, 0.105)
    for x, r, d, mat in [
        (0.14, 0.093, 0.075, ink),
        (0.177, 0.083, 0.012, steel),
        (0.188, 0.076, 0.018, slate),
        (0.197, 0.065, 0.003, glass),
        (0.2, 0.026, 0.004, ink),
        (0.203, 0.008, 0.003, green),
    ]:
        tube(head, mat, (x, 0, 0), r, d, X, 64, 0.001)
    for i in range(5):
        tube(head, steel, (0.125 + i * 0.009, 0, 0), 0.094, 0.002, X)
    for i in range(32):
        a = tau * i / 32
        solid(
            head,
            steel,
            (0.199, 0.071 * sin(a), 0.071 * cos(a)),
            (0.002, 0.0016, 0.009 if i % 4 == 0 else 0.004),
            0,
            (-a, 0, 0),
        )
    tube(None, ink, (-0.5, -6.38, 1.66), 0.044, 0.009, Y)
    tube(None, steel, (-0.5, -6.388, 1.66), 0.023, 0.01, Y, 6, 0.001)
    for i in range(18):
        a = pi * i / 17
        solid(
            None,
            white,
            (-0.5 + 0.051 * cos(a), -6.377, 1.66 + 0.051 * sin(a)),
            (0.009 if i % 3 == 0 else 0.005, 0.002, 0.0018),
            0,
            (0, -a, 0),
        )
    solid(head, green, (0.011, -0.112, -0.011), (0.105, 0.002, 0.006))
    for f in range(1, 45):
        key(head, f, rotation_euler=(0, -0.11 - 0.52 * smooth(4, 37, f), 0))
    light(
        "Sky strip", (0.17, -6.62, 2.4), head.location, 26, (0.52, 0.79, 1), 0.31, 0.064
    )
    view(
        "datum",
        57,
        5.6,
        ((0.34, -7.12, 1.91), (-0.42, -6.2, 1.68)),
        ((0.39, -6.89, 2.07), (-0.41, -6.2, 1.73)),
    )


def report():
    station = obj("Survey console", None, (-2, 6.2, 1.77), rot=(0, 0, -pi / 2))
    solid(station, slate, (0, 0, -0.19), (0.075, 0.054, 0.21), 0.01)
    solid(station, slate, (0, 0, 0), (0.58, 0.066, 0.328), 0.023)
    solid(station, ink, (0, -0.034, 0), (0.54, 0.012, 0.292), 0.009)
    screen = paint("Readout", (0.005, 0.016, 0.025), 0.04, 0.26, glow=0.55)
    amber = paint("Load list", (1, 0.52, 0.11), glow=1.8)
    solid(station, screen, (0, -0.041, 0), (0.508, 0.003, 0.257))
    for side in [-1, 1]:
        solid(station, gold, (0.283 * side, 0, 0), (0.024, 0.084, 0.269), 0.01)
        for z in [-0.136, 0.136]:
            tube(station, steel, (0.268 * side, -0.036, z), 0.006, 0.009, Y, 6)
    # A miniature of the same four rings. A07 turns green on acceptance.
    for j, n in enumerate([8, 16, 24, 32]):
        for i in range(n):
            angle = tau * (i + 0.5) / n
            radius = 0.024 + j * 0.019
            active = j == 0 and i == 6
            m = green if active else steel
            solid(
                station,
                m,
                (-0.148 - radius * cos(angle), -0.044, radius * sin(angle)),
                (0.016, 0.001, radius * tau / n * 0.83),
                0,
                (0, angle, 0),
            )
    text(station, amber, (0.092, -0.045, 0.090), "BOW  SHIELD     /     A07", 0.019)
    solid(station, steel, (0.091, -0.045, 0.068), (0.26, 0.001, 0.001))
    text(station, green, (0.091, -0.045, 0.03), "FIT VERIFIED", 0.031)
    for z, label, value in [
        (-0.033, "TRANSPORT", "By sector"),
        (-0.082, "ASSEMBLY", "Earth orbit"),
    ]:
        text(station, amber, (0.012, -0.045, z), label, 0.013)
        text(station, lamp, (0.154, -0.045, z), value, 0.022)
    solid(station, steel, (0.091, -0.045, -0.002), (0.26, 0.001, 0.001))
    for j in range(6):
        solid(
            station,
            ink,
            (0.29, -0.042, 0.016 * j - 0.042),
            (0.009, 0.004, 0.005),
            0.001,
        )
    for i in range(8):
        led = solid(
            station, green, (-0.218 + 0.02 * i, -0.046, -0.104), (0.014, 0.002, 0.004)
        )
        key(led, 120 + i * 2, hide_render=True)
        key(led, 121 + i * 2, hide_render=False)
    light(
        "Console rim",
        (-1.4, 6.76, 2.5),
        station.location,
        23,
        (1, 0.67, 0.4),
        0.45,
        0.14,
    )
    view(
        "report",
        50,
        5.6,
        ((-3.25, 5.71, 1.89), (-2.04, 6.19, 1.77)),
        ((-3.21, 6, 1.815), (-2.04, 6.19, 1.77)),
    )


def survey():
    for name in ["Torque carriage", "Fastener"]:
        for part in O[name].children_recursive:
            part.hide_render = True
    for name in ["Task light", "Task light.001", "Haze"]:
        O[name].hide_render = True
    stand()
    tracker()
    view(
        "upright",
        22,
        5.6,
        ((-36, 12, 11.8), (6, 0, 9.35)),
        ((-34, 7, 10.8), (6, 0, 9.45)),
    )
    report()


{"driver": driver, "table": table, "survey": survey}[unit]()
expose()
