"""A07 from transport cradle to the bow. Blender 5.2, metres, 24 fps."""

from pathlib import Path
import sys
from math import cos, sin, pi, tau, radians
import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "renders/voyage28"
OUT.mkdir(exist_ok=True)
sys.path[:0] = [
    str(HERE.parent / x)
    for x in ("freight", "assembly", "cinema", "draft", "emergency", "cast")
]
from shots import spans
from yard import Yard
from look import setup

unit = sys.argv.pop(sys.argv.index("--") + 1)
if unit == "pack":
    from factory import Hall

    k = Hall()
    k.floor()
    k.hall()
    k.clutter()
    k.light()
else:

    class Earth(Yard):
        def load(self):
            if unit == "yard":
                super().load()

    k = Earth((-0.66, -0.56, 0.54))
    if unit == "yard":
        k.dock()
        for prop in k.parts["04"].objects:
            if prop.name.endswith("06B"):
                prop.hide_render = True
        k.cradles(set(range(1, 13)) - {6})
from set11 import (
    scene as s,
    stage,
    solid,
    text,
    tube,
    obj,
    wire,
    paint,
    dolly,
    key,
    smooth,
    light,
    X,
    Y,
    shell,
)

proof = stage.args.proof
setup(s, bool(proof))
if proof:
    s.cycles.device = "CPU"
    s.render.threads_mode = "FIXED"
    s.render.threads = 5
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.36
s.render.use_compositing = False
s.cycles.samples = stage.args.samples or (4 if proof else 7)
s.cycles.max_bounces = 3
s.cycles.transparent_max_bounces = 24
s.cycles.use_animated_seed = False
s.frame_start = 1
TIMES = {n: (a, b) for n, a, b, label in spans(unit)}
s.frame_end = max(b for a, b in TIMES.values())
s.view_settings.exposure = -0.79 if unit == "pack" else 0.18
front = (pi / 2, 0, -pi / 2)
gold = paint("Safety orange", (0.78, 0.203, 0.018), 0.28, 0.34, 31)
black = paint("Carbon composite", (0.018, 0.024, 0.032), 0.24, 0.44, 48)
grey = paint("Anodized titanium", (0.14, 0.185, 0.21), 0.73, 0.32, 75)
silver = paint("Nickel", (0.49, 0.54, 0.58), 0.83, 0.24, 85)
ivory = paint("Ceramic white", (0.73, 0.73, 0.695), 0.08, 0.46, 24)
foil = paint("Blanket", (0.68, 0.32, 0.068), 0.87, 0.39, 12)
blue = paint("Array cells", (0.016, 0.052, 0.126), 0.47, 0.23, 97)
mint = paint("Contact lamp", (0.12, 1, 0.61), glow=3)
amber = paint("Standby", (1, 0.31, 0.03), glow=2.7)
led = paint("Strip", (0.61, 0.8, 1), glow=5)


def group(name, p=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    return obj(name, None, p, parent, rot)


def pin(parent, m, p, r, h, n=40, b=0.001):
    return tube(parent, m, p, r, h, X, n, b)


def line(parent, m, p, q, r):
    a, b = V(p), V(q)
    return tube(
        parent,
        m,
        (a + b) * 0.5,
        r,
        (b - a).length,
        (b - a).to_track_quat("Z", "Y").to_euler(),
        12,
    )


def lens(name, mm, start, end, stop=6):
    a, b = TIMES[name]
    c = dolly(
        name,
        mm,
        stop,
        [
            (t, p, at, focus[0] if focus else at)
            for t, (p, at, *focus) in [(a, start), (b, end)]
        ],
    )
    c.data.clip_end = 32000
    return c


def move(o, a, b, p, q):
    for f in range(a, b + 1):
        key(o, f, location=V(p).lerp(V(q), smooth(a, b, f)))


def lathe(parent, m, profile, n=72):
    return shell(
        m.name,
        m,
        [
            [(x, r * cos(i * tau / n), r * sin(i * tau / n)) for i in range(n)]
            for x, r in profile
        ],
        parent,
        False,
    )


# Every setup reuses the actual polar edges and finish of the fit-check part.
with bpy.data.libraries.load(str(OUT.parent / "voyage26/table.blend")) as (_, dst):
    dst.objects = ["A07 | flight face", "Shield sectors", "Sector bolts", "Carrier"]
sources = {o.name: o.data for o in dst.objects}


def stamp(parent, m, p, label, size):
    return text(parent, m, p, label, size, front)


def panel(parent, name, at=(0, 0, 0)):
    body = group(name, at, parent)
    obj(name + " skin", sources["A07 | flight face"], (0, 0, 0), body)
    # Low-profile mechanical pickup, concentric with the tool's locking collet.
    for x, r, h, m in [
        (-0.109, 0.25, 0.018, grey),
        (-0.129, 0.185, 0.023, black),
        (-0.151, 0.13, 0.025, silver),
        (-0.193, 0.064, 0.06, grey),
        (-0.23, 0.093, 0.025, silver),
    ]:
        pin(body, m, (x, 0.81, -2), r, h)
    for i in range(8):
        a = i * tau / 8
        pin(
            body,
            silver,
            (-0.127, 0.81 + 0.214 * cos(a), -2 + 0.214 * sin(a)),
            0.015,
            0.018,
            6,
        )
    solid(body, black, (-0.102, 0.83, -2.62), (0.004, 0.83, 0.293), 0.001)
    stamp(body, ivory, (-0.105, 0.83, -2.61), name, 0.209)
    solid(body, gold, (-0.105, 0.83, -2.747), (0.003, 0.83, 0.024))
    for y, z in [(0.16, -3.126), (0.16, -1.06), (0.632, -0.863), (2.098, -2.323)]:
        pin(body, grey, (-0.105, y, z), 0.055, 0.01)
        pin(body, black, (-0.111, y, z), 0.033, 0.003)
    return body


def pallet(parent):
    tray = group("Transport pallet", parent=parent)
    solid(tray, grey, (1.89, 1.12, -2), (0.18, 3.04, 3.04), 0.028)
    for y in [-0.33, 2.57]:
        for z in [-3.45, -0.55]:
            solid(tray, ivory, (0.85, y, z), (2.06, 0.105, 0.105), 0.01)
            for x in [-0.11, 1.78]:
                solid(tray, gold, (x, y, z), (0.14, 0.145, 0.145), 0.012)
    for i in range(4):
        x = i * 0.46
        if i:
            panel(tray, ["A07", "A08", "A01", "A02"][i], (x, 0, 0))
        solid(tray, black, (x + 0.07, 1.12, -2), (0.14, 2.96, 2.96), 0.024)
        for y in [-0.33, 2.57]:
            solid(tray, silver, (x + 0.06, y, -2), (0.2, 0.099, 2.89), 0.009)
        for z in [-3.45, -0.55]:
            solid(tray, grey, (x + 0.06, 1.12, z), (0.21, 2.86, 0.102), 0.01)
        for z in [-2.84, -1.39]:
            solid(tray, grey, (x - 0.032, -0.197, z), (0.23, 0.31, 0.222), 0.014)
        for j in range(11):
            solid(
                tray,
                grey,
                (x + 0.01, 2.405, -0.95 - j * 0.213),
                (0.05, 0.225, 0.086),
                0.012,
            )
    for y in [-0.33, 2.57]:
        solid(tray, grey, (1.56, y, -2), (0.48, 0.108, 2.97), 0.009)
        for z in [-3.39, -0.61]:
            line(tray, grey, (-0.14, y, z), (1.85, y, -2), 0.04)
    return tray


def dogs(tray, closing=False):
    for i in range(4):
        for j, z in enumerate([-2.84, -1.39]):
            x = 0.46 * i
            block = group("Hold down", (x, 0, z), tray)
            solid(block, gold, (-0.167, 0, 0), (0.07, 0.35, 0.148), 0.015)
            solid(block, black, (-0.116, 0.104, 0), (0.032, 0.119, 0.135), 0.005)
            pin(block, silver, (-0.212, -0.108, 0), 0.044, 0.023, 6)
            solid(block, black, (-0.204, 0.044, 0), (0.006, 0.111, 0.084), 0.002)
            for d in [-0.025, 0.025]:
                solid(
                    block,
                    ivory,
                    (-0.209, 0.045 + d, 0),
                    (0.004, 0.015, 0.082),
                    0,
                    (0.42, 0, 0),
                )
            if i == 0 and unit in ("yard", "pack"):
                a, b = TIMES["tie" if closing else "free"]
                opened = (0, -0.238, z)
                locked = (0, 0, z)
                move(
                    block,
                    a + 5,
                    b - 9,
                    *((opened, locked) if closing else (locked, opened)),
                )
    for i in range(4):
        # The opposite dog moves normal to the 45 degree radial edge.
        corner = group(
            "Diagonal clamp", (0.46 * i, 1.62, -1.62), tray, (-pi * 0.75, 0, 0)
        )
        solid(corner, grey, (-0.03, -0.198, 0), (0.23, 0.318, 0.22), 0.012)
        jaw = group("Opposite dog", parent=corner)
        solid(jaw, gold, (-0.167, 0, 0), (0.07, 0.35, 0.15), 0.012)
        solid(jaw, black, (-0.116, 0.104, 0), (0.032, 0.119, 0.135), 0.005)
        pin(jaw, silver, (-0.211, -0.108, 0), 0.044, 0.02, 6)
        if i == 0 and unit in ("yard", "pack"):
            a, b = TIMES["tie" if closing else "free"]
            opened = (0, -0.238, 0)
            move(
                jaw,
                a + 5,
                b - 9,
                *((opened, (0, 0, 0)) if closing else ((0, 0, 0), opened)),
            )
    for i in range(2):
        solid(tray, gold, (0.835, (-0.392, 2.632)[i], -2), (0.56, 0.014, 1.3))
    solid(tray, black, (-0.05, 1.12, -3.443), (0.091, 1.84, 0.177), 0.014)
    stamp(tray, ivory, (-0.097, 1.12, -3.44), "ORION   /   RING A    02", 0.102)


def pack():
    # Turn the cassette face up on its handling dolly.
    pallet_root = group("Shipping fixture", (-19, 0, 2.51), rot=X)
    panel(pallet_root, "A07")
    tray = pallet(pallet_root)
    dogs(tray, True)
    base = group("Ground cart", (-21, 1.12, 0))
    solid(base, black, (0, 0, 0.4), (3.4, 3.4, 0.28), 0.035)
    for sign in (-1, 1):
        solid(base, gold, (sign * 1.58, 0, 0.5), (0.17, 3.47, 0.22), 0.02)
        for y in [-1.4, 1.4]:
            tube(base, black, (sign * 1.35, y, 0.18), 0.18, 0.25, Y, 32, 0.02)
            tube(base, silver, (sign * 1.35, y, 0.18), 0.093, 0.27, Y)
    light("Skylight", (-21, 4, 8), (-21, 1, 2), 750, (0.55, 0.72, 1), 6, 2)
    light("Work strip", (-20, -2, 4.2), (-21, 1, 2), 195, (1, 0.83, 0.57), 2, 0.15)
    lens(
        "tie",
        54,
        ((-22.49, -0.54, 3.32), (-21.86, 0.017, 2.645)),
        ((-22.32, -0.38, 3.36), (-21.84, 0.08, 2.63)),
        9,
    )
    lens(
        "stack",
        29,
        ((-26.36, -1.92, 5.57), (-21, 1, 1.74)),
        ((-26.94, -2.86, 5.2), (-21, 1, 1.49)),
    )


def render():
    s.frame_set(1)
    if proof:
        for i in proof:
            s.frame_set(i)
            s.render.filepath = str(OUT / "proofs" / f"{unit}-{i:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        s.render.filepath = str(OUT / unit / "####")
        bpy.ops.wm.save_as_mainfile(
            filepath=str(OUT / (unit + ".blend")), compress=True
        )
        if not stage.args.save_only:
            bpy.ops.render.render(animation=True)


def space():
    # Keep the planet's angular size and correct the scaled map's parallax.
    earth = s.objects["Earth"]
    air = s.objects["Air"]
    for o in (earth, air):
        o.scale *= 100
        o.location *= 100
        o.visible_shadow = False
    for f in [1, s.frame_end]:
        key(
            earth,
            f,
            rotation_euler=(radians(70), 0, radians(-100) + 0.00112 * (f - 1) / 24),
        )
    # Shift the camera far plane after the lenses have been constructed.
    for o in s.objects:
        if o.type == "CAMERA":
            o.data.clip_end = 1600000


def bus(parent):
    # The pitch of the two arrays is independent of the pallet locks.
    for x, r, h, m in [
        (2.11, 2.29, 0.29, grey),
        (2.35, 2.33, 0.16, ivory),
        (3.86, 2.18, 2.93, foil),
        (5.74, 2.25, 1.08, ivory),
        (6.67, 2.21, 0.86, grey),
        (7.22, 2.29, 0.24, ivory),
        (7.53, 1.84, 0.5, black),
        (7.91, 1.16, 0.5, grey),
        (8.2, 1.23, 0.18, black),
        (8.344, 1.19, 0.112, silver),
    ]:
        pin(parent, m, (x, 0, 0), r, h, 80, 0.016)
    for x in [2.28, 2.97, 4.59, 5.25, 6.17, 6.29, 6.79, 7.1]:
        pin(parent, black, (x, 0, 0), 2.262, 0.055, 80)
    for i in range(24):
        a = tau * i / 24
        rib = group("Service bay", parent=parent, rot=(a, 0, 0))
        solid(rib, grey, (3.83, 2.195, 0), (2.88, 0.067, 0.044), 0.008)
        solid(rib, ivory, (6.62, 2.231, 0), (0.49, 0.038, 0.44), 0.007)
        solid(rib, black, (6.62, 2.26, 0), (0.35, 0.03, 0.35), 0.005)
        for j in range(4):
            solid(rib, grey, (6.62, 2.28, -0.132 + 0.086 * j), (0.34, 0.018, 0.021))
        if i % 6 == 3:
            solid(rib, black, (5.81, 2.31, 0), (0.62, 0.27, 0.39), 0.038)
            for sign in [-1, 1]:
                pin(rib, silver, (5.81 + sign * 0.34, 2.31, 0), 0.128, 0.104)
                pin(rib, black, (5.81 + sign * 0.398, 2.31, 0), 0.102, 0.018)
            solid(rib, led, (5.79, 2.452, 0), (0.24, 0.018, 0.067))
        if i % 3 == 0:
            pin(rib, grey, (8.282, 1.182, 0), 0.077, 0.19, 12)
            line(rib, grey, (7.24, 2.11, 0), (8.21, 1.14, 0), 0.068)
    for side in (-1, 1):
        for a in [-0.12, 0.12]:
            line(parent, grey, (6.42, a, 2.2 * side), (6.42, a, 2.51 * side), 0.085)
        hinge = group("Solar hinge", (6.42, 0, 2.53 * side), parent)
        tube(hinge, grey, (0, 0, 0), 0.15, 1.74, Y)
        for j in range(3):
            leaf = group("Array panel", (-0.98 - 1.42 * j, 0, 0), hinge)
            solid(leaf, silver, (0, 0, 0), (1.4, 1.78, 0.065), 0.012)
            for z in [-0.036, 0.036]:
                solid(leaf, blue, (0, 0, z), (1.35, 1.72, 0.012))
                for i in range(1, 8):
                    solid(
                        leaf,
                        grey,
                        (-0.675 + i * 0.16875, 0, 1.2 * z),
                        (0.008, 1.72, 0.003),
                    )
                for y in [-0.58, 0, 0.58]:
                    solid(leaf, silver, (0, y, 1.2 * z), (1.35, 0.014, 0.003))
        for y in [-0.72, 0.72]:
            solid(hinge, grey, (-2.39, y, 0), (4.78, 0.051, 0.081))
        if unit == "orbit":
            a, b = TIMES["unfold"]
            for f, angle in [(a - 1, 0), (a, 0.09), (b, 0.58)]:
                key(hinge, f, rotation_euler=(0, side * angle, 0))
        else:
            hinge.rotation_euler.y = side * pi / 2


def fairing(booster):
    profile = [
        (-7.3, 0.018),
        (-7.15, 0.59),
        (-6.48, 1.33),
        (-5.36, 2.12),
        (-4.05, 2.69),
        (-2.72, 2.965),
        (-1.75, 3.04),
        (8.4, 3.04),
    ]
    for sign in (-1, 1):
        half = group("Shroud half")
        arc = [pi * (i / 64 - 0.5) + (pi if sign < 0 else 0) for i in range(65)]
        points = [(x, r * cos(a), r * sin(a)) for x, r in profile for a in arc]
        faces = [
            (j, j + 1, j + 66, j + 65) for j in range(len(points) - 65) if j % 65 != 64
        ]
        wall = k.mesh("Payload fairing", points, faces, ivory, half, True)
        wall.modifiers.new("Shell thickness", "SOLIDIFY").thickness = 0.046
        for x, m, w in [
            (-1.69, grey, 0.075),
            (-1.52, grey, 0.045),
            (1.27, gold, 0.57),
            (7.94, black, 0.28),
            (8.21, grey, 0.095),
        ]:
            k.band("Band", x, (0, 0, 0), 3.041, w, arc[0], arc[-1], m, 0.012, half)
        for a in (arc[0], arc[-1]):
            wire(half, grey, [[(x, r * cos(a), r * sin(a)) for x, r in profile]], 0.033)
        for x in [-1.22, 3.45, 7.64]:
            for a in arc[2::10]:
                solid(
                    half,
                    grey,
                    (x, 3.048 * cos(a), 3.048 * sin(a)),
                    (0.22, 0.024, 0.126),
                    0.004,
                    (a, 0, 0),
                )
        for side in [-1, 1]:
            if side == sign:
                text(
                    half,
                    black,
                    (4.67, side * 3.054, 0),
                    "ORION",
                    0.74,
                    (pi / 2, 0, pi if side > 0 else 0),
                )
        first, last = TIMES["shell"]
        for f in range(first, last + 1):
            t = max(0, (f - first - 6) / 24)
            # Springs give each shell lateral velocity. Both halves coast forward clear of the aft lip.
            key(
                half,
                f,
                location=(-0.19 * t, sign * 2.35 * t, 0),
                rotation_euler=(0, 0, -sign * 0.103 * t),
            )
        for f, hide in [(last, False), (last + 1, True)]:
            for o in half.children_recursive:
                key(o, f, hide_render=hide)


def exhaust(parent):
    # A thin, expanding emissive plume with no opaque end cap.
    for i in range(6):
        m = paint("Exhaust", (0.33, 0.56, 1), glow=1)
        tree = m.node_tree
        q = tree.nodes.new
        link = tree.links.new
        tx = q("ShaderNodeTexCoord")
        sep = q("ShaderNodeSeparateXYZ")
        link(tx.outputs["Generated"], sep.inputs[0])
        power = q("ShaderNodeMath")
        power.operation = "SUBTRACT"
        power.inputs[0].default_value = 1
        link(sep.outputs[0], power.inputs[1])
        fall = q("ShaderNodeMath")
        fall.operation = "POWER"
        fall.inputs[1].default_value = 4
        link(power.outputs[0], fall.inputs[0])
        density = q("ShaderNodeMath")
        density.operation = "MULTIPLY"
        density.inputs[1].default_value = 0.023 + 0.062 * i
        link(fall.outputs[0], density.inputs[0])
        mix = q("ShaderNodeMixShader")
        link(density.outputs[0], mix.inputs[0])
        link(q("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        glow = q("ShaderNodeEmission")
        glow.inputs[0].default_value = (0.18 + 0.128 * i, 0.40 + 0.107 * i, 1, 1)
        glow.inputs[1].default_value = 1.65 + i * 1.6
        link(glow.outputs[0], mix.inputs[2])
        link(mix.outputs[0], tree.nodes["Material Output"].inputs[0])
        plume = lathe(
            parent, m, [(28.31, 1.61 - 0.15 * i), (54 - 3.85 * i, 10 - 1.6 * i)]
        )
        plume.visible_shadow = False
        for f, hide in [(72, False), (73, True)]:
            key(plume, f, hide_render=hide)


def orbit():
    craft = group("Cargo vehicle")
    mount = group("Flight pallet", (0, -1.12, 2), craft)
    panel(mount, "A07")
    dogs(pallet(mount))
    bus(craft)
    stage2 = group("Upper stage")
    for x, r, h, m in [
        (8.62, 3.045, 0.44, black),
        (16.65, 2.99, 15.66, ivory),
        (24.14, 3.02, 1.28, grey),
        (25, 2.18, 0.54, foil),
        (25.41, 1.7, 0.32, black),
    ]:
        pin(stage2, m, (x, 0, 0), r, h, 96, 0.028)
    for x in [9, 9.3, 13.68, 13.82, 21.5, 23.27, 24, 24.63]:
        pin(stage2, black, (x, 0, 0), 3.036, 0.066, 96)
    for i in range(16):
        a = tau * i / 16
        solid(
            stage2,
            grey,
            (23.96, 3.03 * cos(a), 3.03 * sin(a)),
            (0.85, 0.09, 0.16),
            0.012,
            (a, 0, 0),
        )
    for sign in [-1, 1]:
        solid(stage2, grey, (16.38, sign * 2.89, 0.81), (15.4, 0.15, 0.23), 0.034)
    lathe(
        stage2,
        grey,
        [
            (25.53, 0.81),
            (25.84, 0.49),
            (26.53, 1.14),
            (27.37, 1.51),
            (28.35, 1.69),
            (28.35, 1.57),
            (27.38, 1.43),
            (26.56, 1.08),
            (25.83, 0.41),
        ],
    )
    for i in range(19):
        u = i / 18
        lathe(
            stage2,
            silver,
            [
                (26.58 + 1.74 * u + d, 1.18 + 0.53 * (1 - (1 - u) ** 1.62))
                for d in [0, 0.028]
            ],
        )
    for j in range(12):
        a = tau * j / 12
        mount = group("Payload adapter", parent=stage2, rot=(a, 0, 0))
        solid(mount, silver, (8.38, 1.85, 0), (0.07, 1.12, 0.15), 0.009)
        pin(mount, grey, (8.31, 2.38, 0), 0.101, 0.15, 12)
        pin(mount, gold, (8.225, 2.38, 0), 0.058, 0.061, 12)
        solid(mount, grey, (10, 2.986, 0), (0.86, 0.06, 0.47), 0.02)
        for i in range(6):
            solid(mount, black, (9.71 + i * 0.11, 3.019, 0), (0.056, 0.013, 0.35))

    fairing(stage2)
    exhaust(stage2)
    for f in range(141, 205):
        t = (f - 141) / 24
        key(stage2, f, location=(0.68 * t, 0, 0))
        key(craft, f, location=(-0.42 * t, 0, 0))
    for part in stage2.children_recursive:
        if part.visible_shadow:
            key(part, 204, hide_render=False)
            key(part, 205, hide_render=True)
    lens("ascent", 46, ((27, -76, 4), (12, 0, 0)), ((21, -71, 2), (11, 0, 0)))
    lens("shell", 38, ((-0.38, -16.9, 22.2), (1, 0, 0)), ((-6, -15.8, 24), (1, 0, 0)))
    lens("coast", 46, ((1, -22, 4), (7, 0, 0)), ((-1, -24, 5), (6, 0, 0)))
    lens("unfold", 37, ((-10, -11, 6), (1, 0, 0)), ((-12, -9, 5), (1, 0, 0)))
    space()


def reveal(o, f, show=True):
    key(o, f - 1, hide_render=show)
    key(o, f, hide_render=not show)


def shipyard():
    # The berth is fixed to the open side of the same portal as the tank yard.
    bars = []
    for z in [-11.5, 11.5]:
        bars += k.truss((-4.4, -18, z), (-4.4, 13, z), 0.7)
        for y in [-9.5, 13]:
            bars += k.truss((-4.4, y, z), (8, y, z), 0.71)
            bars += k.truss((8, y, z), (8, y, z * 13.2 / 11.5), 0.72)
        solid(None, gold, (-4, -2.5, z), (0.096, 31, 0.177))
    bars += k.truss((9.7, -13.88, -13.2), (9.7, -13.88, 13.2), 0.99)
    for z in [-13.2, 13.2]:
        bars += k.truss((9.7, -13.88, z), (9.7, -9.5, z), 1)
    k.bars("Berth extension", bars, k.steel, sides=8)
    port = group("Hard dock", (8.4, -13.88, -2))
    for x, r, h, m in [
        (0.053, 1.24, 0.106, grey),
        (0.18, 1.29, 0.148, ivory),
        (0.36, 1.08, 0.24, black),
        (0.74, 1.32, 0.56, grey),
    ]:
        pin(port, m, (x, 0, 0), r, h, 80, 0.008)
    for i in range(16):
        a = tau * (i + 0.5) / 16
        latch = group("Capture hook", parent=port, rot=(a, 0, 0))
        solid(latch, grey, (0.25, 1.24, 0), (0.39, 0.248, 0.18), 0.022)
        solid(latch, gold, (-0.069, 1.358, 0), (0.58, 0.11, 0.15), 0.011)
        cam = solid(latch, silver, (-0.333, 1.35, 0), (0.072, 0.128, 0.145), 0.009)
        a, b = TIMES["berth"]
        move(cam, b - 14, b - 4, (-0.333, 1.35, 0), (-0.333, 1.236, 0))
        for mat, flag in [(amber, False), (mint, True)]:
            lamp = solid(latch, mat, (0.28, 1.377, 0), (0.103, 0.024, 0.094), 0.012)
            reveal(lamp, b - 3, flag)


def backing():
    # Split the source mesh by connected island and use the exact fit-check radii.
    import bmesh
    from math import atan2

    src = sources["Shield sectors"]
    counts = [8, 16, 24, 32]
    done = TIMES["middle"][0]
    last = TIMES["rim"][0]
    parts = [[], [], [], []]
    bm = bmesh.new()
    bm.from_mesh(src)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.tag:
            continue
        todo = [v]
        island = []
        while todo:
            u = todo.pop()
            if u.tag:
                continue
            u.tag = True
            island.append(u)
            todo.extend(e.other_vert(u) for e in u.link_edges)
        center = sum((w.co for w in island), V()) / len(island)
        ring = sum(center.length > r for r in [3.3, 5.7, 7.9])
        j = int((atan2(center.z, center.y) % tau) * counts[ring] / tau)
        batch = (
            0 if ring == 0 and 2 <= j <= 5 else 1 if ring < 3 else 3 if j == 24 else 2
        )
        parts[batch].append((ring, j, [w.index for w in island]))
    bm.free()
    assert [len(block) for block in parts] == [4, 43, 31, 1]
    end = group("D25")
    for j, block in enumerate(parts):
        verts = {ix for _, _, indices in block for ix in indices}
        bm = bmesh.new()
        bm.from_mesh(src)
        bmesh.ops.delete(
            bm, geom=[v for v in bm.verts if v.index not in verts], context="VERTS"
        )
        mesh = src.copy()
        bm.to_mesh(mesh)
        bm.free()
        part = obj(
            ["Inner row", "Inboard rows", "Rim row", "D25 skin"][j],
            mesh,
            (0, 0, 0),
            end if j == 3 else None,
        )
        if j:
            reveal(part, done if j == 1 else last)
    obj("Centre boss", sources["Carrier"], (0, 0, 0))
    for r in [0.86, 3.3, 5.7, 7.9, 9.71]:
        k.band("Radial seat", -0.008, (0, 0, 0), r - 0.014, 0.009, 0, tau, grey, 0.028)
    for r0, r1, count in zip([0.9, 3.3, 5.7, 7.9], [3.3, 5.7, 7.9, 9.67], counts):
        for j in range(count):
            angle = tau * j / count
            solid(
                None,
                grey,
                (-0.004, (r1 + r0) / 2 * cos(angle), (r1 + r0) / 2 * sin(angle)),
                (0.008, r1 - r0, 0.017),
                0,
                (angle, 0, 0),
            )
    fix = [[], [], [], []]
    for g, block in enumerate(parts):
        for ring, j, _ in block:
            for r in [[1.07, 3.13], [3.47, 5.53], [5.87, 7.73], [8.07, 9.5]][ring]:
                for sign, edge in [(1, j), (-1, j + 1)]:
                    a = edge * tau / counts[ring] + sign * 0.16 / r
                    p = V((0, r * cos(a), r * sin(a)))
                    fix[g].append((p + V((-0.1, 0, 0)), p + V((-0.122, 0, 0)), 0.033))
    for i, rods in enumerate(fix):
        bolts = k.bars("Fitted heads", rods, silver, end if i == 3 else None)
        if i:
            reveal(bolts, done if i == 1 else last)
    for r in [1.07, 3.13]:
        for a in [-pi / 2 + 0.16 / r, -pi / 4 - 0.16 / r]:
            p = (0, r * cos(a), r * sin(a))
            pin(None, grey, p, 0.089, 0.001)
            pin(None, black, (-0.001, p[1], p[2]), 0.02, 0.002)
    solid(end, black, (-0.102, 0.86, -9.2), (0.004, 0.73, 0.208))
    stamp(end, ivory, (-0.105, 0.86, -9.2), "D25", 0.158)
    for x, r, h, mat in [
        (-0.112, 0.24, 0.024, grey),
        (-0.145, 0.136, 0.047, silver),
        (-0.199, 0.068, 0.064, grey),
        (-0.23, 0.093, 0.025, silver),
    ]:
        pin(end, mat, (x, 0.86, -8.72), r, h)
    for o in end.children_recursive:
        reveal(o, last)
    return end


def robot():
    bridge = group("Moving bridge")
    k.bars(
        "Carriage mast",
        k.truss((-4.39, 0, -11.5), (-4.39, 0, 11.5), 0.56),
        silver,
        bridge,
    )
    for y in [-0.27, 0.27]:
        solid(bridge, grey, (-4.04, y, 0), (0.11, 0.1, 23))
    for z in [-11.5, 11.5]:
        solid(bridge, gold, (-4.38, 0, z), (0.99, 1.55, 1.07), 0.052)
        for y in [-0.55, 0.55]:
            pin(bridge, black, (-3.88, y, z), 0.25, 0.16)
    slide = group("Linear carriage", parent=bridge)
    solid(slide, ivory, (-3.76, 0, 0), (0.42, 1.03, 1.36), 0.065)
    solid(slide, gold, (-3.48, 0, 0), (0.17, 0.95, 0.98), 0.04)
    pin(slide, black, (-2.87, 0, 0), 0.392, 1.15)
    for x in [-3.34, -3.22, -2.46]:
        pin(slide, silver, (x, 0, 0), 0.407, 0.068)
    head = group("Wrist")
    pin(head, silver, (-1.72, 0, 0), 0.305, 2.1)
    for x, r, h, m in [
        (-0.854, 0.326, 0.12, black),
        (-0.72, 0.35, 0.21, ivory),
        (-0.586, 0.326, 0.085, gold),
        (-0.464, 0.299, 0.156, grey),
        (-0.34, 0.274, 0.14, black),
        (-0.262, 0.181, 0.036, silver),
    ]:
        pin(head, m, (x, 0, 0), r, h)
    for i in range(8):
        a = tau * i / 8
        rib = group("Finger", parent=head, rot=(a, 0, 0))
        solid(rib, grey, (-0.47, 0.294, 0), (0.34, 0.078, 0.067), 0.012)
        solid(rib, led, (-0.357, 0.337, 0), (0.076, 0.015, 0.057), 0.004)
        jaw = solid(rib, gold, (-0.232, 0.177, 0), (0.146, 0.059, 0.055), 0.007)
        foot = solid(rib, silver, (-0.192, 0.136, 0), (0.036, 0.108, 0.05), 0.008)
        for o, y in [(jaw, 0.177), (foot, 0.136)]:
            for f, offset in [
                (TIMES["reach"][1] - 14, 0.055),
                (TIMES["reach"][1] - 3, 0),
                (TIMES["clearance"][0], 0),
                (TIMES["clearance"][0] + 11, 0.055),
                (TIMES["rim"][0], 0),
            ]:
                key(o, f, location=(o.location.x, y + offset, 0))
    light(
        "Wrist inspection",
        (-0.32, -0.4, 0.32),
        (0, -0.55, -0.7),
        15,
        (0.56, 0.76, 1),
        0.23,
        0.058,
        head,
    )
    return bridge, slide, head


def runner(head, plate):
    # Time cut after seating. A short secondary slide runs one captive screw home.
    a, b = TIMES["lock"]
    bracket = group("Fastening slide", parent=head)
    line(bracket, grey, (-0.79, 0, 0), (-0.79, -0.65, -1.126), 0.062)
    line(bracket, silver, (-0.47, 0, 0), (-0.79, -0.65, -1.126), 0.034)
    tool = group("Bolt driver", (0, -0.65, -1.126), bracket)
    for x, r, h, mat in [
        (-0.698, 0.12, 0.32, grey),
        (-0.492, 0.145, 0.384, gold),
        (-0.292, 0.131, 0.098, black),
        (-0.208, 0.058, 0.103, silver),
    ]:
        pin(tool, mat, (x, 0, 0), r, h)
    socket = group("Socket", parent=tool)
    pin(socket, grey, (-0.154, 0, 0), 0.066, 0.054, 6)
    pin(tool, led, (-0.315, 0, 0), 0.136, 0.012)
    solid(socket, ivory, (-0.21, 0, 0.058), (0.067, 0.016, 0.004))
    bolt = group("A07 captive bolt", parent=plate)
    pin(bolt, silver, (0, 0, 0), 0.026, 0.018, 6)
    solid(bolt, black, (-0.0093, 0, 0), (0.001, 0.029, 0.003))
    for f in range(a, b + 1):
        turn = smooth(a + 5, b - 13, f)
        x = 0.0035 * (turn - 1)
        key(
            bolt,
            f,
            location=(-0.121 + x, 0.16, -3.126),
            rotation_euler=(turn * tau, 0, 0),
        )
        key(tool, f, location=(x - 0.177 * smooth(b - 12, b, f), -0.65, -1.126))
        key(socket, f, rotation_euler=(turn * tau, 0, 0))
    for part in bracket.children_recursive:
        reveal(part, a)
        reveal(part, b + 1, False)
    for y, z in [(0.16, -1.06), (0.632, -0.863), (2.098, -2.323)]:
        pin(plate, silver, (-0.121, y, z), 0.026, 0.018, 6)


def yard():
    s.render.use_motion_blur = False
    shipyard()
    last = backing()
    bridge, slide, head = robot()
    craft = group("Cargo vehicle")
    bus(craft)
    mount = group("Flight pallet", (0, -1.12, 2), craft)
    dogs(pallet(mount))
    moving = panel(None, "A07")
    runner(head, moving)
    light(
        "Berth flood",
        (7.96, -16.2, -0.92),
        (8.36, -15.08, -1.81),
        26,
        (0.62, 0.76, 1),
        0.3,
    )
    for child in craft.children_recursive:
        reveal(child, TIMES["middle"][0], False)
    # A rigid chain of temporary constraints, baked in world coordinates.
    # Cuts skip the long rail strokes and intervening launches.
    for name, a, b, _ in spans(unit):
        for f in range(a, b + 1):
            u = (f - a) / (b - a)
            cx = 0
            if name == "arrival":
                cx = -2 + 0.6 * u
            if name == "berth":
                cx = -0.14 * (1 - smooth(a - 11, b - 16, f))
            key(craft, f, location=(cx, -13.88, -2))
            x, y = cx, -15
            if name == "extract":
                x = -0.48 * smooth(a, b, f)
            elif name == "traverse":
                x, y = -0.48, -8.25 + 0.81 * u
            elif name == "locate":
                x, y = -0.48, -0.32 * (1 - smooth(a - 13, b - 6, f))
            elif name == "joint":
                x, y = -0.2 * (1 - smooth(a - 11, b - 5, f)), 0
            elif a >= TIMES["lock"][0]:
                x, y = 0, 0
            key(moving, f, location=(x, y, 0))
            hx, hy, hz = x, y + 0.81, -2
            dx = 0
            if name in ("arrival", "berth", "middle", "built"):
                hx, hy, hz = -0.75, (9.9 if name != "built" else -16), 1
            if name == "reach":
                hx = -0.28 * (1 - smooth(a - 7, b - 15, f))
            if name == "clearance":
                hx = -0.53 * smooth(a + 12, b, f)
            if name == "rim":
                dx = -0.23 * (1 - smooth(a - 8, b - 15, f))
                hx, hy, hz = dx, 0.86, -8.72
            key(last, f, location=(dx, 0, 0))
            key(bridge, f, location=(0, hy, 0))
            key(slide, f, location=(0, 0, hz))
            key(head, f, location=(hx, hy, hz))

    lens("arrival", 33, ((-25, -39, 8), (3, -7, -1)), ((-26, -36, 7), (3, -7, -1)))
    lens(
        "berth",
        34,
        ((8.14, -17.69, -1.37), (8.36, -15.08, -1.84)),
        ((8.03, -17.19, -1.23), (8.36, -15.08, -1.82)),
    )
    lens(
        "reach",
        53,
        ((-0.74, -15.76, -1.46), (-0.39, -14.19, -2)),
        ((-0.5, -15.64, -1.59), (-0.24, -14.19, -2)),
    )
    lens(
        "free",
        40,
        ((-0.85, -15.52, -3.22), (-0.155, -15, -2.84)),
        ((-0.83, -15.39, -3.16), (-0.155, -15.12, -2.84)),
    )
    lens(
        "extract",
        39,
        ((-3, -20.4, 0.51), (-0.1, -13.88, -2)),
        ((-2.64, -20.1, 0.69), (-0.52, -13.88, -2)),
    )
    lens(
        "traverse",
        30,
        ((-13, -17.7, 3), (-1, -8.6, -2)),
        ((-12, -16, 3), (-1, -7.2, -2)),
    )
    lens(
        "locate",
        36,
        ((-6.88, 4.85, -0.89), (-0.3, 0.44, -2)),
        ((-6.35, 4.27, -0.8), (-0.24, 0.73, -2)),
    )
    lens(
        "joint",
        41,
        ((-1.12, -1.16, -3.61), (-0.16, 0, -3.04)),
        ((-1.15, -0.96, -3.54), (-0.09, 0.075, -3.04)),
        11,
    )
    lens(
        "lock",
        47,
        ((-0.44, -0.64, -2.98), (-0.252, 0.16, -3.126)),
        ((-0.48, -0.642, -2.98), (-0.25, 0.16, -3.126)),
        12,
    )
    lens(
        "clearance",
        36,
        ((-2.68, -2, -1.13), (-0.26, 0.81, -2.17)),
        ((-3.12, -2.22, -1.13), (-0.37, 0.81, -2.14)),
    )
    lens("middle", 32, ((-51, -10, 5), (0, 0, 0)), ((-49, -8, 4), (0, 0, 0)))
    lens(
        "rim",
        32,
        ((-4.25, 4.35, -10.51), (-0.2, 0.9, -8.92)),
        ((-3.88, 4.15, -10.36), (-0.19, 0.9, -8.9)),
    )
    lens("built", 38, ((-66, -77, 23), (24, 0, 0)), ((-62, -82, 20), (29, 0, 0)))
    space()


{"pack": pack, "orbit": orbit, "yard": yard}[unit]()
render()
