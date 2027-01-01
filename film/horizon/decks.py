"""Departure at the three D1 desks and the D6 camera bench. Metres, up toward the bow."""

from math import sin, cos, pi, tau
from pathlib import Path
import sys
import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / p) for p in ("inserts", "performance", "reaction")]
import stage
from stage import scene, paint, obj, solid, tube, text, wire, light, camera, key, Y
from panorama import window, display
from timing import STARTS, BREAK, FRAMES, CONTACT
from observer import Mara, Observer, black
from mara import axes, rot, ramp
from acting import arm, bake
import detail

stage.OUT = stage.ROOT / "renders/voyage22"
stage.OUT.mkdir(parents=True, exist_ok=True)
steel = paint("Titanium", (0.25, 0.28, 0.32), 0.79, 0.29, 98)
shell = paint("Enamel", (0.29, 0.33, 0.35), 0.38, 0.43, 74)
trim = paint("Graphite", (0.026, 0.037, 0.053), 0.38, 0.34)
pad = paint("Slate weave", (0.036, 0.059, 0.079), 0, 0.68, 410)
webbing = paint("Harness", (0.016, 0.021, 0.032), 0, 0.67, 490)
leather = paint("Oxide", (0.335, 0.098, 0.035), 0, 0.51, 350)
orange = paint("Grip", (0.78, 0.15, 0.014), 0.3)
amber = paint("Reading", (1, 0.39, 0.082), glow=4)
white = paint("Type", (0.63, 0.79, 0.92), glow=0.76)
green = paint("Armed", (0.14, 0.86, 0.59), glow=2.2)
wall = display(FRAMES)

# Use the fitted tour desks, backup terminal and maintenance cartridges.
# Deck frame: stage (x,y,z) = ship (y,-z,23.30-x).
with bpy.data.libraries.load(str(stage.ROOT / "models/habitat-tour/Orion-Ascent.blend")) as (
    src,
    dst,
):
    dst.collections = [n for n in src.collections if n.startswith(("D1   Focus", "D6   Life"))]
assert len(dst.collections) == 2
mount = Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 23.30), (0, 0, 0, 1)))
for room in dst.collections:
    scene.collection.children.link(room)
    room.hide_render = room.hide_viewport = False
    for o in list(room.all_objects):
        assert not o.parent
        name = o.name.split(".")[0]
        hide = (
            o.type == "LIGHT"
            or name
            in {
                "Virtual window",
                "Seat pan",
                "Seat back",
                "Seat pedestal",
                "Head pad",
                "Restraint",
                "Anchor",
            }
            or abs(o.location.y) > 6
            or (o.type == "FONT" and ("SIM" in o.data.body or not o.data.body.isascii()))
        )
        o.hide_render = o.hide_viewport = hide
        o.matrix_world = mount @ o.matrix_basis
        if name == "Diffuser" or name == "Light strip":
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs[
                "Emission Strength"
            ].default_value = 0.65
bpy.context.view_layer.update()
for z in (2.81, -12.19):
    solid(None, trim, (0, 0, z), (11.5, 11.5, 0.02))
window("D1 | Earth", wall, (0, -4.075, 1.81), 5.54, 1.43, 2.38)


def label(value, p, size):
    text(None, white, p, value, size, (pi / 2, 0, pi))


label("D1   /   EARTH     •     ENHANCED", (0, -4.071, 1.063), 0.041)
for x in (-1.9, 0, 1.9):
    # Latched personal terminals remain below the shared window.
    solid(None, black, (x, -3.597, 1.094), (0.51, 0.018, 0.34), 0.009)
    label(("LINK", "FLIGHT", "NAV")[round(x / 1.9) + 1], (x, -3.586, 1.168), 0.039)
    for k in range(8):
        solid(
            None,
            green if k < 6 else amber,
            (x - 0.14 + k * 0.04, -3.585, 1.055),
            (0.026, 0.008, 0.01),
        )
    light("Screen return", (x, -3.98, 1.57), (x, -2.8, 1.12), 16, (0.32, 0.58, 1), 1.68, 0.8)
    lamp = light(
        "Task strip", (x + 0.38, -2.54, 2.58), (x, -2.89, 1.11), 29, (1, 0.56, 0.27), 1.3, 0.18
    )
    key(lamp.data, 1, energy=41)
    key(lamp.data, 56, energy=14)
    light("Rim", (x - 0.65, -2.27, 1.98), (x, -2.85, 1.1), 9, (0.44, 0.72, 1), 0.74, 0.17)
for x in (-0.925, 0.925):
    solid(None, trim, (x, -4.067, 1.81), (0.012, 0.013, 1.43), 0.004)
light("D1 return", (0, 1.0, 2.43), (0, -1.34, 1.2), 85, (0.4, 0.64, 1), 3.7, 1.2)
light("Glasses edge", (-0.74, -3.39, 1.67), (0, -2.95, 1.256), 6, (1, 0.59, 0.28), 0.3, 0.06)
D6 = -15


def bench(x, y, h):
    return (x, -y, h + D6)


solid(None, trim, bench(0.82, 2.299, 1.665), (1.205, 0.09, 0.76), 0.038)
solid(None, steel, bench(0.82, 2.32, 1.18), (0.104, 0.074, 0.34), 0.015)
window("D6 | Earth", wall, bench(0.82, 2.25, 1.665), 1.146, 0.648, 1.23)
label("D6   /   CAMERA SERVICE", bench(0.82, 2.249, 1.318), 0.033)
light(
    "D6 return", bench(0.87, 2.16, 1.73), bench(0.96, 1.12, 1.24), 14, (0.24, 0.54, 1), 1.18, 0.47
)
light("Bench", bench(0.13, 1.83, 2.48), bench(0.39, 1.5, 1.11), 43, (1, 0.65, 0.36), 1.2, 0.25)
light("D6 rim", bench(1.48, 0.1, 2.25), bench(1.04, 1.21, 1.2), 32, (0.41, 0.8, 1), 0.62, 0.18)
light("D6 service", bench(-2.2, 1.52, 2.4), bench(0, 3.3, 1.39), 76, (0.42, 0.57, 0.94), 1.65)
# The optics in the old tour are outside the D6 collection. Seat the
# three concentric barrels in the orange collars retained on the bench.
glass = paint("Coated objective", (0.016, 0.048, 0.08), 0.66, 0.09)
for x in (0.87, 0.57, -0.27):
    for r, y, m in [
        (0.088, 1.788, trim),
        (0.077, 1.765, steel),
        (0.072, 1.758, black),
        (0.055, 1.748, glass),
        (0.029, 1.744, black),
    ]:
        tube(None, m, bench(x, y, 1.165), r, 0.021, Y, 48, 0.003)
    for sign in (-1, 1):
        for dz in (-0.08, 0.08):
            tube(None, steel, bench(x + sign * 0.084, 1.789, 1.165 + dz), 0.008, 0.02, Y, 8)
solid(None, steel, (2.192, -3.217, 0.882), (0.097, 0.106, 0.011), 0.004)
SEATS = [(0, -2.83, 0), (1.9, -2.83, 0), bench(0.94, 1.14, 0), (-1.9, -2.83, 0)]
HIP = 0.574


def seat(i):
    x, y, z0 = SEATS[i]
    a = 0
    root = obj(f"Station {i+1:02}", None, (x, y, z0), rot=(0, 0, a))
    for z, w, d, h, m in [
        (0.063, 0.52, 0.56, 0.109, steel),
        (0.203, 0.396, 0.43, 0.28, trim),
        (0.35, 0.62, 0.56, 0.12, shell),
        (0.425, 0.58, 0.546, 0.127, pad),
    ]:
        solid(root, m, (0, -0.067, z), (w, d, h), 0.04)
    solid(root, trim, (0, 0.221, 0.777), (0.56, 0.143, 0.815), 0.06)
    solid(root, pad, (0, 0.134, 0.779), (0.51, 0.112, 0.76), 0.044)
    solid(root, shell, (0, 0.288, 0.81), (0.475, 0.032, 0.613), 0.015)
    solid(root, trim, (0, 0.311, 0.84), (0.394, 0.023, 0.485), 0.01)
    solid(root, leather, (0, 0.139, 1.207), (0.328, 0.12, 0.17), 0.054)
    text(root, white, (0, 0.325, 0.924), f"0{i+1}", 0.133, (pi / 2, 0, pi))
    for j in range(5):
        solid(root, black, (0, 0.328, 0.702 + j * 0.026), (0.24, 0.014, 0.011), 0.003)
    for s in (-1, 1):
        for z in (0.616, 1.055):
            tube(root, steel, (s * 0.174, 0.326, z), 0.012, 0.012, Y, 8)
        solid(root, steel, (s * 0.293, 0.012, 0.548), (0.042, 0.132, 0.271), 0.012)
        solid(root, trim, (s * 0.293, -0.152, 0.643), (0.112, 0.594, 0.087), 0.03)
        solid(root, leather, (s * 0.293, -0.148, 0.696), (0.111, 0.571, 0.039), 0.014)
        solid(root, black, (s * 0.293, -0.386, 0.712), (0.106, 0.126, 0.017), 0.007)
        solid(root, steel, (s * 0.293, -0.387, 0.722), (0.084, 0.102, 0.006), 0.003)
        solid(root, green, (s * 0.293, -0.453, 0.646), (0.049, 0.009, 0.008), 0.003)
        solid(root, steel, (s * 0.136, -0.41, 0.077), (0.19, 0.35, 0.05), 0.017)
        solid(root, webbing, (s * 0.136, -0.49, 0.176), (0.19, 0.07, 0.028), 0.014)
        # Webbing passes over the shoulders and meets at a lap release.
        path = [
            (s * u, v, z)
            for u, v, z in [
                (0.133, 0.171, 1.064),
                (0.128, -0.02, 1.14),
                (0.114, -0.18, 1.07),
                (0.109, -0.226 if i in (1, 2) else -0.193, 0.988),
                (0.085, -0.222 if i in (1, 2) else -0.203, 0.91),
                (0.028, -0.193, 0.735),
                (0.018, -0.174, 0.667),
                (0.159, -0.135, 0.667),
                (0.209, 0.06, 0.535),
            ]
        ]
        for j in range(-4, 5):
            wire(
                root,
                webbing if abs(j) < 4 else trim,
                [[(u + 0.005 * j, v, z) for u, v, z in path]],
                0.0034,
            )
    solid(root, steel, (0, -0.174, 0.679), (0.118, 0.033, 0.079), 0.014)
    solid(root, orange, (0, -0.195, 0.679), (0.073, 0.02, 0.036), 0.006)
    return Matrix.Translation((x, y, z0 + HIP)) @ Matrix.Rotation(a, 4, "Z")


def perform(actor, i, f):
    p = actor.joints
    breath = sin(tau * f / (107 + 7 * i) + 2 * i)
    blink = sum(
        ramp((f - t) / 2) - ramp((f - t - 3) / 4) for t in (32 + 13 * i, 110 + 7 * i, 210 + 16 * i)
    )
    glance = ramp((f - 98) / 18) - ramp((f - 125) / 14)
    gaze = ramp((f - 95) / 5) - ramp((f - 121) / 6)
    listen = ramp((f - 12 - i * 5) / 29)
    look = [-0.08, -0.27, -0.47, 0.29][i] * listen
    turn = [0.72, 0.13, 0, 0][i]
    pitch = 0.21 - 0.37 * listen + 0.19 * glance + 0.01 * breath + 0.035 * ramp((f - BREAK) / 16)
    if i == 2:
        look = -0.65 + 0.29 * ramp((f - 177) / 38)
        pitch = 0.18 - 0.19 * ramp((f - 175) / 37) + 0.01 * breath
    head = rot("Z", look + turn * glance) @ rot("X", pitch)
    r = dict(
        spine03=rot("X", 0.015 + 0.009 * breath),
        spine01=rot("X", 0.017 * breath),
        neck01=rot("Z", 0.32 * (look + turn * glance)),
        head=head,
        jaw=head,
    )
    shoulder = p["spine03"] + r["spine03"] @ (p["spine01"] - p["spine03"])
    for suffix, s in ((".L", 1), (".R", -1)):
        r["eye" + suffix] = rot("Z", look + turn * (0.39 * gaze + 0.86 * glance) - 0.02 * s) @ rot(
            "X", pitch - 0.04
        )
        r["orbicularis03" + suffix] = head @ rot("X", 0.102 + 0.62 * blink)
        r["orbicularis04" + suffix] = head @ rot("X", -0.16 * blink)
        r["upperleg01" + suffix] = rot("X", -1.48)
        r["lowerleg01" + suffix] = rot("X", 0.024)
        r["foot" + suffix] = rot("X", 0.08)
        a = shoulder + r["spine01"] @ (p["upperarm01" + suffix] - p["spine01"])
        scale = actor.rig.scale
        wrist = Vector(
            (
                s * 0.292 / scale.x,
                -0.242 / scale.y,
                ((0.927 if i == 1 and s == 1 else 0.761) - HIP) / scale.z,
            )
        )
        upper, lower = arm(p, suffix[1], a, wrist, Vector((s * 0.45, 0.82, -0.72)))
        r["upperarm01" + suffix], r["lowerarm01" + suffix] = upper, lower
        rest = axes(
            p["finger3-1" + suffix] - p["wrist" + suffix],
            p["finger5-1" + suffix] - p["finger2-1" + suffix],
        )
        hand = axes((0, -1, 0.012), (s, 0, 0)) @ rest.transposed()
        r["wrist" + suffix] = hand
        for j in range(1, 6):
            lift = 0
            if (i, s, j) == (1, 1, 2):
                lift = sum(0.52 * (ramp((f - t + 7) / 5) - ramp((f - t + 2) / 2)) for t in CONTACT)
            for k in (1, 2, 3):
                r[f"finger{j}-{k}" + suffix] = (
                    rot("X", (0.022 if j == 3 else (0.062 if j == 2 else 0.052)) * k - lift) @ hand
                )
    bake(actor, f, r)


# Mara fits the jacket trim on the first instance of the base mesh.
for i in (2, 0, 1, 3):
    name = ("Li Yan", "Ilya", "Mara", "Crew 04")[i]
    actor = (Mara if i == 2 else Observer)(seat(i))
    actor.rig.name = actor.col.name = name
    actor.rig.scale = [(1.05, 1, 1.01), (1.18, 1.06, 1.085), (1.05, 1.05, 1.05), (1.12, 1, 1.04)][i]
    if i != 2:
        actor.style(i == 0)
    if i != 0:
        # A thin waveguide frame with a graphite temple on each side.
        for sign in (-1, 1):
            ring = [
                (
                    sign * 0.032 + 0.027 * cos(j * tau / 56),
                    -0.146,
                    0.675 + 0.023 * sin(j * tau / 56),
                )
                for j in range(57)
            ]
            actor.line("Rim", [ring], steel, 0.0016)
            actor.line(
                "Temple",
                [
                    [
                        (sign * 0.059, -0.146, 0.678),
                        (sign * 0.078, -0.106, 0.679),
                        (sign * 0.082, -0.032, 0.669),
                    ]
                ],
                black,
                0.0045,
            )
        actor.line(
            "Bridge",
            [[(-0.006, -0.146, 0.677), (0, -0.15, 0.68), (0.006, -0.146, 0.677)]],
            steel,
            0.0015,
        )
    for sign in (-1, 1):
        actor.ellipsoid("AR sensor", (sign * 0.066, -0.137, 0.681), (0.003, 0.004, 0.003), green)
    if i == 0:
        detail.fringe(actor, True)
    else:
        lens = paint("Waveguide", (0.32, 0.57, 0.68), 0.84, 0.13)
        tree = lens.node_tree
        mix = tree.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 0.033
        tree.links.new(tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        tree.links.new(tree.nodes["Principled BSDF"].outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], tree.nodes["Material Output"].inputs[0])
        for sign in (-1, 1):
            actor.ellipsoid("Lens", (sign * 0.032, -0.146, 0.675), (0.0268, 0.002, 0.023), lens)
    body = next(o for o in actor.col.objects if o.name.startswith("body"))
    if i == 3:
        for m, rgb in [(actor.orange, (0.53, 0.39, 0.19)), (actor.hair, (0.004, 0.002, 0.002))]:
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    for v in body.data.vertices:
        p = body.data.color_attributes["Tint"].data[v.index]
        tone = [1, 0.71, 1, 0.41][i]
        p.color = (*[v * tone for v in p.color[:3]], 1)
        if i in (1, 3) and 0.56 < v.co.z < 0.635:
            v.co.x *= 1.08
    if i == 2:
        detail.complexion(actor, True, body)
    if i == 3:
        # Keep the small iris visible against the specular image of the wall.
        for m in (actor.white, actor.iris, actor.pupil):
            bs = m.node_tree.nodes["Principled BSDF"]
            bs.inputs["Specular IOR Level"].default_value = 0.045
            bs.inputs["Roughness"].default_value = 0.42
        actor.white.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
            0.18,
            0.14,
            0.12,
            1,
        )
    else:
        detail.cornea(actor, i == 0)
    for o in actor.col.objects:
        if o.type == "CURVE":
            o.data.bevel_resolution = 0
        if o.type == "MESH" and "Smooth" in o.modifiers:
            o.modifiers["Smooth"].render_levels = 1
    for f in range(1, FRAMES + 1):
        perform(actor, i, f)

light(
    "Optical test", bench(-0.2, 1.35, 1.7), bench(0.65, 1.75, 1.17), 3, (0.37, 0.77, 1), 0.25, 0.04
)
scene.view_settings.exposure = -0.98
scene.render.use_motion_blur = False
scene.cycles.use_animated_seed = False
scene.cycles.samples = stage.args.samples or 4
scene.render.resolution_x, scene.render.resolution_y = 960, 400
camera(1, "Flight desks", (0, -0.88, 2.13), (0, -3.43, 1.45), 15, 8)
camera(STARTS["taps22"], "Two taps", (2.443, -3.449, 1.071), (2.192, -3.227, 0.911), 48, 9)
camera(STARTS["yan22"], "Yan hears Ilya", (-0.462, -3.74, 1.39), (0.068, -2.935, 1.251), 55, 3.5)
camera(
    STARTS["optics22"],
    "Camera service",
    bench(1.378, 0.12, 1.58),
    bench(0.608, 1.718, 1.305),
    27,
    7.1,
)
camera(
    STARTS["mara22"],
    "Mara checks the feed",
    bench(0.029, 1.549, 1.292),
    bench(0.80, 1.262, 1.273),
    54,
    4,
)
eye = camera(
    STARTS["lens22"], "AR | Mara", bench(0.904, 1.268, 1.30), bench(0.528, 2.108, 1.295), 20, 9
)
eye.data.clip_start = 0.132
camera(
    STARTS["home22"], "Earth above the desks", (3.031, -1.264, 1.374), (0.53, -3.38, 1.405), 25, 6.3
)
stage.render("decks", FRAMES)
