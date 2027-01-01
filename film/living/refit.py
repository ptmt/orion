"""Orion departure interiors. Run in the packed Cut 22 set with --keep."""

from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "inserts"))
assert "--keep" in sys.argv and "D1 | Earth" in bpy.context.scene.objects
from stage import scene, ROOT, paint, solid, text, tube, light, wire, Y

OUT = ROOT / "renders/living"
OUT.mkdir(exist_ok=True, parents=True)
scene.render.use_motion_blur = False
scene.cycles.diffuse_bounces = 2
scene.view_settings.exposure = -0.56
scene.frame_set(56)
# Cut 22 used a solid ceiling to stand in for the missing D5 floor.
cap = [
    o
    for o in scene.objects
    if abs(o.location.z + 12.19) < 0.001 and o.dimensions.x > 11
]
assert len(cap) == 1
cap[0].hide_render = cap[0].hide_viewport = True
mount = Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 23.30), (0, 0, 0, 1)))
with bpy.data.libraries.load(str(ROOT / "models/habitat-tour/Orion-Ascent.blend")) as (
    src,
    dst,
):
    dst.collections = [
        n
        for n in src.collections
        if n[:2] in ("D2", "D3", "D4", "D5") and "Detail" not in n
    ]
assert len(dst.collections) == 4
for room in dst.collections:
    scene.collection.children.link(room)
    room.hide_render = room.hide_viewport = False
    for o in list(room.all_objects):
        o.matrix_world = mount @ o.matrix_basis
        if o.type == "LIGHT" or (
            o.type == "FONT" and not o.data.body.replace("•", "").isascii()
        ):
            o.hide_render = o.hide_viewport = True
bpy.context.view_layer.update()


def grain(name, a, b, scale):
    m = paint(name, a, rough=0.53, grain=135)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = scale
    link(nodes["Texture Coordinate"].outputs["Object"], stretch.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 4
    noise.inputs["Distortion"].default_value = 0.48
    link(stretch.outputs[0], noise.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    for el, col, pos in zip(ramp.color_ramp.elements, (a, b), (0.26, 0.76)):
        el.color = (*col, 1)
        el.position = pos
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    return m


ash = grain("Ash print", (0.23, 0.092, 0.039), (0.68, 0.418, 0.204), (2, 72, 48))
oak = grain(
    "Smoked vertical grain", (0.11, 0.038, 0.015), (0.44, 0.185, 0.077), (64, 56, 1.8)
)
bone = paint("Shell white", (0.77, 0.711, 0.586), rough=0.49, grain=185)
stone = paint("Putty", (0.41, 0.36, 0.30), grain=135)
dark = paint("Deep petrol", (0.016, 0.039, 0.043), rough=0.61)
metal = paint("Satin nickel", (0.44, 0.43, 0.387), 0.78, 0.31, 90)
bronze = paint("Champagne anodised", (0.55, 0.31, 0.149), 0.65, 0.38, 165)
linen = paint("Flax", (0.684, 0.56, 0.399), rough=0.81, grain=410)
pine = paint("Juniper", (0.039, 0.176, 0.141), rough=0.79, grain=370)
rust = paint("Madder", (0.487, 0.105, 0.05), rough=0.78, grain=354)
ochre = paint("Turmeric", (0.74, 0.363, 0.067), rough=0.73, grain=390)
blue = paint("Denim", (0.055, 0.122, 0.21), rough=0.8, grain=424)
fog = paint("Sea glass", (0.22, 0.403, 0.387), rough=0.58, grain=260)
warm = paint("Shielded light", (1, 0.56, 0.245), glow=4)
white = paint("Daylight strip", (0.92, 0.958, 1), glow=3)
honey = (1, 0.636, 0.361)
day = (1, 0.896, 0.74)
sky = (0.58, 0.79, 1)
rng = Random(27)
front = (pi / 2, 0, pi)
identity = (pine, rust, ochre, blue)


def deck(n):
    global group, z0
    z0 = 3 * (1 - n)
    group = bpy.data.collections.new(f"Living | D{n}")
    scene.collection.children.link(group)
    return next(
        c
        for c in bpy.data.collections
        if c.name.startswith(f"D{n}   ") and "Detail" not in c.name
    )


def place(p):
    x, y, z = p
    return (x, y, z + z0)


def add(o, name):
    o.name = name
    scene.collection.objects.unlink(o)
    group.objects.link(o)
    return o


def box(name, m, p, w, d, h, b=0.012, rot=(0, 0, 0)):
    return add(
        solid(None, m, place(p), (w, d, h), min(b, 0.48 * min(w, d, h)), rot), name
    )


def knob(name, m, p, r, h, rot=Y):
    return add(tube(None, m, place(p), r, h, rot, 32, min(r * 0.16, h * 0.24)), name)


def line(name, m, path, r):
    return add(wire(None, m, [[place(p) for p in path]], r), name)


def label(value, p, size=0.029, m=bone, rot=front):
    return add(text(None, m, place(p), value, size, rot), value)


def lamp(name, p, target, power, color, size, width=None):
    return add(light(name, place(p), place(target), power, color, size, width), name)


def hide(o):
    o.hide_viewport = o.hide_render = True


def surfaces(room, changes, omit=()):
    for o in list(room.all_objects):
        kind = o.name.split(".")[0]
        if kind in omit:
            hide(o)
        elif kind in changes:
            o.material_slots[0].link = "OBJECT"
            o.active_material = changes[kind]


def slats(x, y, lo, hi, n, pitch, mat=oak):
    for i in range(n):
        box(
            "Removable fluting",
            mat,
            (x + pitch * (i - (n - 1) / 2), y, (lo + hi) / 2),
            0.73 * pitch,
            0.036,
            hi - lo,
            0.009,
        )


def volume(x, y, z, w, mat):
    box("Book block", mat, (x, y, z), w, 0.143, 0.204, 0.004)
    for dz in (-0.061, 0.059, 0.069):
        box("Spine foil", bronze, (x, y + 0.072, z + dz), 0.83 * w, 0.002, 0.003)


def dial(x, y, z):
    knob("Dial recess", dark, (x, y, z), 0.041, 0.014)
    knob("Knurled dial", metal, (x, y + 0.015, z), 0.033, 0.026)
    box("Index", dark, (x, y + 0.029, z + 0.018), 0.003, 0.003, 0.022)


def flight():
    room = deck(1)
    surfaces(
        room,
        {
            "Desk": ash,
            "Window sill": ash,
            "Leg": dark,
            "Writing pad": pine,
            "Drawer": stone,
            "Floor cassette": blue,
            "Acoustic liner": bone,
        },
        ("Acoustic divider", "Keyboard row"),
    )
    for o in list(scene.objects):
        if o.name.startswith("Glasses edge"):
            o.visible_glossy = False
    for side in (-1, 1):
        x = side * 3.088
        box("Side return", dark, (x, -4.04, 1.44), 0.50, 0.086, 2.50)
        slats(x, -3.98, 0.22, 2.68, 10, 0.048)
        box("Reveal", warm, (side * 2.849, -3.967, 1.75), 0.014, 0.016, 1.74)
        lamp(
            "Reveal wash",
            (side * 2.81, -3.78, 1.78),
            (x, -3.99, 1.78),
            9,
            honey,
            1.64,
            0.055,
        )
        box("Lined wing", pine, (side * 3.27, -3.14, 1.45), 0.085, 1.69, 2.50, 0.04)
        for j in range(10):
            box(
                "Welt", fog, (side * 3.226, -3.86 + j * 0.155, 1.47), 0.007, 0.009, 2.36
            )
        # Lower the old screens below seated eye height, clear of the taps.
        x = 0.95 * side
        box("Desk fin", pine, (x, -3.57, 0.988), 0.076, 0.842, 0.335, 0.037)
        box("Bound edge", ash, (x, -3.57, 1.147), 0.084, 0.838, 0.029)
        for j in range(5):
            box(
                "Fin quilting", fog, (x, -3.146, 0.903 + 0.043 * j), 0.052, 0.005, 0.005
            )
    box("Header", ash, (0, -3.91, 2.648), 5.72, 0.44, 0.087, 0.033)
    box("Reflected light", warm, (0, -3.733, 2.602), 5.49, 0.044, 0.008)
    for j in range(8):
        box("Baffle", ash, (0, -3.61 + j * 0.155, 2.68), 6.47, 0.058, 0.094, 0.018)
    lamp("Desk daylight", (0, -2.58, 2.56), (0, -3.42, 0.84), 115, day, 5.6, 0.57)
    lamp("Seat bounce", (0, -1.27, 2.31), (0, -2.6, 0.87), 88, honey, 4, 0.83)
    for j, (x, mat) in enumerate([(1.9, rust), (0, pine), (-1.9, blue)]):
        for row in range(4):
            for i in range(14):
                box(
                    "Keycap",
                    stone if i < 13 else mat,
                    (x + 0.031 * (i - 6.5), -3.54 + 0.039 * row, 0.925),
                    0.028,
                    0.03,
                    0.012,
                    0.003,
                )
        box("Desk nosing", oak, (x, -3.122, 0.818), 1.825, 0.024, 0.062)
        box("Seat inset", mat, (x, -2.501, 0.839), 0.37, 0.015, 0.466)
        for i in range(7):
            box(
                "Seat rib",
                mat,
                (x + 0.047 * (i - 3), -2.489, 0.78),
                0.043,
                0.022,
                0.28,
                0.011,
            )
        box("Seat trim", bronze, (x, -2.476, 0.974), 0.277, 0.012, 0.008)
        label(("02", "01", "04")[j], (x, -2.472, 1.028), 0.075)
        # Work light, audio and a recessed cradle for a closed flask.
        a = x - 0.69
        box("Control base", dark, (a, -3.66, 0.934), 0.299, 0.149, 0.155, 0.029)
        dial(a + 0.079, -3.583, 0.937)
        label("LIGHT", (a - 0.052, -3.581, 0.956), 0.023)
        for i in range(4):
            box(
                "Setting",
                warm,
                (a - 0.089 + 0.025 * i, -3.58, 0.924),
                0.018,
                0.006,
                0.007,
            )
        knob("Flask socket", metal, (a, -3.314, 0.881), 0.067, 0.048, (0, 0, 0))
        knob("Insulated flask", mat, (a, -3.314, 0.983), 0.051, 0.174, (0, 0, 0))
        knob("Flask cap", dark, (a, -3.314, 1.076), 0.052, 0.021, (0, 0, 0))
        knob("Seal ring", bronze, (a, -3.314, 1.064), 0.052, 0.006, (0, 0, 0))


def workshop():
    room = deck(6)
    surfaces(
        room,
        {
            "Workbench": ash,
            "Repair mat": pine,
            "Process column": stone,
            "Band": dark,
            "Camera cartridge": bone,
            "Bench pedestal": dark,
            "Drawer": stone,
            "Acoustic liner": bone,
        },
    )
    box("Work edge", oak, (0, -1.489, 0.97), 2.61, 0.027, 0.10)
    for i in range(51):
        box(
            "Bench scale",
            linen,
            (-1.25 + 0.05 * i, -1.474, 0.998),
            0.003,
            0.003,
            0.03 if i % 5 == 0 else 0.014,
        )
    box("Instrument rail", dark, (-0.84, -2.297, 1.52), 0.92, 0.081, 0.95, 0.04)
    for j in range(11):
        box(
            "Captive track",
            metal,
            (-0.84, -2.248, 1.17 + 0.072 * j),
            0.865,
            0.018,
            0.012,
        )
    for j in range(6):
        x = -1.173 + j * 0.094
        knob("Bit", metal, (x, -2.169, 1.406), 0.009, 0.276, (0, 0, 0))
        knob(
            "Tool grip",
            ochre if j < 2 else rust,
            (x, -2.169, 1.62),
            0.029,
            0.184,
            (0, 0, 0),
        )
        box("Spring clip", metal, (x, -2.196, 1.569), 0.067, 0.122, 0.034)
    for i in range(3):
        knob("Filter case", dark, (-0.539, -2.189, 1.31 + i * 0.179), 0.078, 0.107)
        knob("Filter rim", bronze, (-0.539, -2.13, 1.31 + i * 0.179), 0.063, 0.014)
        knob("Cap", metal, (-0.539, -2.119, 1.31 + i * 0.179), 0.052, 0.011)
    label("LENS SERVICE", (-0.877, -2.217, 1.86), 0.045)
    box("Shaded hood", pine, (-0.855, -2.103, 2.006), 0.934, 0.456, 0.06)
    box("Inspection strip", white, (-0.855, -1.956, 1.968), 0.865, 0.056, 0.018)
    lamp(
        "Tool wash", (-0.84, -1.94, 1.949), (-0.83, -2.18, 1.26), 15, day, 0.819, 0.088
    )
    for x in (-1.077, -0.804, -0.531):
        box("Parts bin", dark, (x, -1.783, 1.073), 0.25, 0.408, 0.081)
        box("Parts lid", fog, (x, -1.783, 1.118), 0.235, 0.397, 0.013)
        box("Thumb latch", bronze, (x, -1.562, 1.092), 0.093, 0.037, 0.03)
    lamp("Face bounce", (1.02, -0.88, 2.26), (0.62, -1.77, 1.026), 41, day, 1.93, 0.36)
    lamp("Workshop fill", (-0.4, 0.74, 2.48), (0, -2, 1.22), 130, honey, 3.8, 1.07)
    for x in (-1.54, 1.54):
        box("Service batten", oak, (x, -2.734, 1.394), 0.13, 0.14, 2.731)
        box("Indirect strip", warm, (x, -2.658, 1.394), 0.038, 0.017, 2.59)


def archive(o, power):
    m = o.active_material.copy()
    o.active_material = m
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    tex = next(n for n in tree.nodes if n.type == "TEX_IMAGE")
    tree.links.new(tex.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    bs.inputs["Emission Strength"].default_value = power
    bs.inputs["Specular IOR Level"].default_value = 0.06
    return m


def fabric(name, mat, c, size, ripple):
    # A lightly compressed, channel-stitched cushion with rounded hems.
    w, d, h = size
    verts, faces = [], []
    n, k = (16, 8) if name == "Basil leaf" else (160, 64)

    def shape(x):
        return abs(x) ** 0.34 * (-1 if x < 0 else 1)

    for i in range(k + 1):
        lat = pi * (i / k - 0.5)
        for j in range(n):
            u, v = shape(cos(j * tau / n)) * shape(cos(lat)), shape(
                sin(j * tau / n)
            ) * shape(cos(lat))
            p = shape(sin(lat))
            fold = 0.011 * cos(14 * u + 11 * v) + 0.008 * sin(31 * u - 18 * v)
            q = p * (1 + fold - ripple * cos(5 * pi * u) ** 16)
            verts.append((u * w / 2, v * d / 2, h * q / 2))
            if i:
                a = (i - 1) * n + j
                b = (i - 1) * n + (j + 1) % n
                faces.append((a, b, b + n, a + n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.materials.append(mat)
    o = bpy.data.objects.new(name, mesh)
    o.location = place(c)
    group.objects.link(o)
    return o


def quarters():
    room = deck(2)
    surfaces(
        room,
        {
            "Cabin partition": bone,
            "Sliding screen": pine,
            "Cabin back": oak,
            "Window sill": ash,
            "Sleep platform": oak,
            "Quilt": linen,
            "Footlocker": pine,
            "Desk": ash,
            "Drawer": stone,
            "Floor cassette": fog,
            "Padded pocket": blue,
            "Lamp shade": dark,
            "Desk mat": pine,
        },
        (
            "Acoustic groove",
            "Light cove",
            "Diffuser",
            "Pillow",
            "Sleep belt",
            "Belt buckle",
            "Buckle release",
            "Webbing",
            "Folded throw",
            "Woven stripe",
            "Mended edge",
            "Channel",
            "Line",
            "PERSONAL",
            "Pen",
            "Monitor arm",
            "Display",
            "Sun",
            "Sky",
            "Horizon",
            "Reading light",
            "Lamp switch",
            "Switch bezel",
        ),
    )
    for o in list(room.all_objects):
        if o.name.startswith("Virtual window"):
            archive(o, 1.58)
        if o.location.y > 0:
            # Leave a lateral path behind the rungs on this side.
            if o.name.startswith("Cabin partition") and abs(o.location.x) > 3:
                o.scale.y *= (2.97 - 0.238) / 2.97
                o.location.y += 0.119
            if o.name.startswith("Sliding screen"):
                o.location.y += 0.238
            if o.name.split(".")[0] == "Desk":
                o.location.y += 0.161
    for j, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        accent = identity[j]
        setback = 0.238 if sy < 0 else 0
        chair_y = 1.663 + (0.13 if sy < 0 else 0)

        def p(x, y, z):
            return sx * x, -sy * y, z

        # Park the moving leaf behind the fixed half. Its travel is lateral.
        leaf = box(
            "Privacy leaf",
            accent,
            p(1.307, 1.187 + setback, 1.4),
            1.426,
            0.073,
            2.778,
            0.028,
        )
        leaf["closed_x"] = sx * 2.731
        box("Wall tablet", dark, p(0.091, 2.32, 1.237), 0.069, 0.738, 0.462, 0.03)
        box("Blackout cover", blue, p(0.133, 2.32, 1.237), 0.02, 0.697, 0.414)
        for i in range(3):
            box(
                "Spine", bronze, p(0.145, 2.042 + i * 0.038, 1.237), 0.005, 0.014, 0.401
            )
        if sy == 1:
            # Miniature cut-paper landscapes, built in relief under the two clips.
            for k, xc in enumerate((1.85, 2.17)):
                box(
                    "Sky print",
                    fog if k == 0 else blue,
                    p(xc, 3.959, 1.384),
                    0.261,
                    0.008,
                    0.174,
                )
                knob(
                    "Moon",
                    ochre if k == 0 else bone,
                    p(xc + 0.06 * (-1) ** k, 3.952, 1.42),
                    0.023,
                    0.008,
                )
                for layer in range(3):
                    heights = [rng.uniform(-0.021, 0.021) for _ in range(8)]
                    for t in range(52):
                        v = t / 51
                        h = (
                            0.067
                            - 0.02 * layer
                            + 0.023 * cos(v * 9 + k + layer)
                            + heights[t // 7] * 0.45
                        )
                        box(
                            "Cut paper",
                            (linen, pine, dark)[layer],
                            p(
                                xc - 0.1275 + t * 0.005,
                                3.945 - 0.006 * layer,
                                1.297 + h * 0.5,
                            ),
                            0.0051,
                            0.005,
                            h,
                            0,
                        )
        box("Upholstered liner", accent, p(1.80, 4.056, 1.283), 2.68, 0.034, 0.64)
        for i in range(10):
            box(
                "Side bolster",
                accent,
                p(3.355, 3.985 - i * 0.095, 1.41),
                0.15,
                0.091,
                2.38,
                0.043,
            )
        box("Headboard", oak, p(3.34, 3.541, 0.671), 0.174, 0.962, 0.686)
        # One independent shutter and two lighting circuits per berth.
        box("Bedside panel", dark, p(3.013, 3.916, 1.38), 0.225, 0.133, 0.386, 0.034)
        for z, word in [(1.485, "AIR"), (1.38, "READ"), (1.275, "VIEW")]:
            knob("Tactile switch", bronze, p(3.056, 3.832, z), 0.034, 0.046)
            label(word, p(2.952, 3.844, z), 0.021, bone, front if sy == 1 else Y)
        if sy < 0:
            box("Return grille", dark, p(2.704, 4.019, 1.87), 0.368, 0.082, 0.304)
            for i in range(8):
                box(
                    "Slat",
                    metal,
                    p(2.704, 3.975, 1.765 + i * 0.03),
                    0.321,
                    0.027,
                    0.012,
                )
            box("Reading visor", dark, p(1.8, 3.982, 1.849), 1.31, 0.187, 0.055)
            for i in range(3):
                box(
                    "Berth drawer",
                    accent,
                    p(1.10 + i * 0.705, 3.062, 0.399),
                    0.68,
                    0.074,
                    0.496,
                )
                box(
                    "Finger pull",
                    bronze,
                    p(1.10 + i * 0.705, 3.015, 0.423),
                    0.154,
                    0.035,
                    0.038,
                )
        box("Task diffuser", warm, p(1.8, 3.934, 1.814), 1.23, 0.055, 0.01)
        fabric("Pillow slip", bone, p(2.586, 3.555, 1.029), (0.542, 0.78, 0.197), 0)
        fabric(
            "Channel cover", accent, p(1.491, 3.556, 0.968), (1.60, 0.926, 0.134), 0.23
        )
        fabric("Lap quilt", linen, p(1.025, 3.56, 1.073), (0.425, 0.87, 0.104), 0.11)
        for x, h in ((1.013, 1.13), (2.135, 1.041)):
            box("Restraint", dark, p(x, 3.562, h), 0.055, 0.928, 0.012)
            for y in (3.104, 4.018):
                box(
                    "Return strap",
                    dark,
                    p(x, y, (h + 0.698) / 2),
                    0.055,
                    0.02,
                    h - 0.687,
                )
            box("Easy release", metal, p(x, 3.22, h + 0.013), 0.117, 0.089, 0.02)
            box("Release bar", ochre, p(x, 3.219, h + 0.025), 0.081, 0.04, 0.011)
        for i in range(24):
            x = 1.214 + i * 0.031
            box("Hem stitch", linen, p(x, 3.093, 0.973), 0.019, 0.005, 0.005)
        for i in range(3):
            box(
                "Patch stripe",
                accent,
                p(0.888 + 0.029 * i, 3.56, 1.126),
                0.014,
                0.762,
                0.007,
            )
        box("Book niche", oak, p(0.851, 3.974, 1.707), 0.63, 0.199, 0.037)
        for i in range(6 + j):
            volume(
                sx * (0.606 + i * 0.054),
                -sy * 3.974,
                1.83,
                0.05,
                rng.choice([accent, linen, ochre, blue, rust]),
            )
        box("Shelf webbing", dark, p(0.85, 3.892, 1.782), 0.611, 0.02, 0.025)
        # An analogue work surface stays usable with the screen off.
        box("Task rail", oak, p(0.164, 2.251, 1.743), 0.216, 1.125, 0.078)
        box("Work light", warm, p(0.232, 2.251, 1.699), 0.04, 1.063, 0.014)
        box(
            "Folding seat", accent, p(0.811, chair_y, 0.478), 0.507, 0.359, 0.116, 0.054
        )
        box("Seat base", dark, p(0.811, chair_y, 0.229), 0.364, 0.247, 0.421, 0.041)
        box("Toe light", warm, p(1.8, 3.066, 0.122), 1.93, 0.017, 0.009)
        lamp(
            "Reading pool",
            p(1.904, 3.826, 1.776),
            p(2.02, 3.375, 0.985),
            9,
            honey,
            1.024,
            0.09,
        )
        lamp(
            "Lake fill",
            p(1.802, 3.772, 2.328),
            p(1.677, 2.558, 1.132),
            27,
            sky,
            1.74,
            0.395,
        )
        lamp(
            "Desk pool",
            p(0.261, 2.252, 1.668),
            p(0.721, 2.233, 0.88),
            6,
            honey,
            0.7,
            0.08,
        )
        lamp(
            "Cabin bounce",
            p(1.788, 1.52 + setback, 2.548),
            p(1.821, 3.534, 1.33),
            46,
            day,
            1.724,
            0.654,
        )
        box(
            "Room cove",
            ash,
            p(1.775, 1.514 + setback, 2.637),
            3.238,
            0.326,
            0.158,
            0.057,
        )
        box(
            "Room cove diffuser",
            warm,
            p(1.78, 1.53 + setback, 2.553),
            2.951,
            0.121,
            0.014,
        )


def garden():
    # A small enclosed propagation cabinet above the service tower.
    leaf = [
        paint("Basil", col, rough=0.53)
        for col in (
            (0.083, 0.305, 0.029),
            (0.166, 0.435, 0.047),
            (0.041, 0.20, 0.051),
            (0.31, 0.53, 0.066),
        )
    ]
    box("Grow liner", pine, (0, -4.348, 1.842), 1.404, 0.075, 1.324)
    for x in (-0.683, 0.683):
        box("Grow jamb", oak, (x, -4.178, 1.826), 0.057, 0.365, 1.343)
    for z in (1.212, 1.842, 2.472):
        box("Tray slide", ash, (0, -4.172, z), 1.382, 0.397, 0.063)
    glass = paint("Grow cover", (0.78, 0.93, 0.95), rough=0.06)
    bs = glass.node_tree.nodes["Principled BSDF"]
    bs.inputs["Transmission Weight"].default_value = 1
    bs.inputs["IOR"].default_value = 1.12
    for z in (1.249, 1.879):
        box("Sealed cover", glass, (0, -3.992, z + 0.276), 1.30, 0.006, 0.556, 0.001)
        box("Grow light", white, (0, -4.095, z + 0.548), 1.276, 0.098, 0.019)
        lamp("Canopy", (0, -4.128, z + 0.521), (0, -4.166, z), 9, day, 1.217, 0.25)
        for j in range(6):
            x = -0.55 + 0.22 * j
            box(
                "Root cassette",
                bone,
                (x, -4.169, z + 0.061),
                0.207,
                0.243,
                0.124,
                0.022,
            )
            box("Moisture strip", dark, (x, -4.046, z + 0.065), 0.073, 0.005, 0.012)
            height = rng.uniform(0.31, 0.464)
            line(
                "Stem",
                leaf[0],
                [(x, -4.164, z + 0.117), (x, -4.168, z + height)],
                0.006,
            )
            for i in range(17):
                theta = i * 2.39 + j
                r = 0.127 * (1 - i / 33)
                a = z + 0.134 + (height - 0.14) * i / 17
                tip = (x + cos(theta) * r, -4.17 + sin(theta) * r, a + 0.062)
                line("Petiole", leaf[2], [(x, -4.166, a), tip], 0.0025)
                o = fabric(
                    "Basil leaf", rng.choice(leaf), tip, (r * 1.13, 0.061, 0.009), 0
                )
                o.rotation_euler = (
                    rng.uniform(-0.72, 0.72),
                    rng.uniform(-0.89, 0.43),
                    theta,
                )
    label("BASIL     /     03", (0, -3.971, 1.841), 0.026, dark)


def common():
    room = deck(3)
    surfaces(
        room,
        {
            "Mess table": ash,
            "Worktop": ash,
            "Door": pine,
            "Splash": fog,
            "Seat pan": rust,
            "Seat back": rust,
            "Head pad": linen,
            "Canister": bone,
            "Floor cassette": stone,
            "Drawer": bone,
            "Acoustic liner": bone,
            "Sofa": pine,
            "Back": pine,
            "Window sill": ash,
        },
        (
            "Display",
            "Line",
            "Channel",
            "03   /   MESS",
            "Light cove",
            "Diffuser",
            "Storage ID",
        ),
    )
    for o in list(room.all_objects):
        if o.name.split(".")[0] in ("Door", "Grip", "Cabinet") and o.location.z > -4.18:
            hide(o)
        if o.name.startswith("Virtual window"):
            archive(o, 1.83)
        if o.name.split(".")[0] in ("Cup", "Service tab"):
            o.material_slots[0].link = "OBJECT"
            o.active_material = identity[
                int(o.location.x > 0) + 2 * int(o.location.y < -2.5)
            ]
    garden()
    for x in (-1.592, 1.592):
        box("Galley overhead", oak, (x, -4.27, 2.221), 1.781, 0.51, 0.698)
        for j in range(4):
            a = x + (j - 1.5) * 0.436
            box("Locker front", ash, (a, -4.009, 2.217), 0.427, 0.053, 0.653)
            box("Push latch", dark, (a, -3.977, 1.994), 0.111, 0.016, 0.028)
        lamp(
            "Counter wash", (x, -3.927, 1.805), (x, -4.075, 0.925), 16, day, 1.43, 0.123
        )
    box("Floating valance", oak, (0, -2.496, 2.63), 2.708, 0.718, 0.203, 0.097)
    box("Table lens", warm, (0, -2.495, 2.523), 2.50, 0.501, 0.021)
    lamp("Supper", (0, -2.492, 2.495), (0, -2.487, 0.81), 74, honey, 2.42, 0.545)
    lamp("Galley bounce", (0, -1.092, 2.412), (0, -3.916, 1.422), 118, day, 4, 0.677)
    for i in range(6):
        x = (i - 2.5) * 0.639
        fabric("Seat cushion", pine, (x, 3.69, 0.713), (0.636, 0.723, 0.158), 0)
        fabric("Back cushion", pine, (x, 4.031, 1.11), (0.636, 0.194, 0.76), 0)
        if i in (0, 1, 4, 5):
            o = fabric(
                "Clipped pillow",
                identity[(i + 1) % 4],
                (x, 3.778, 1.044),
                (0.502, 0.22, 0.49),
                0,
            )
            o.rotation_euler = (rng.uniform(-0.38, -0.16), 0.14 * i - 0.353, 0.123)
        box("Lap loop", dark, (x, 3.358, 0.635), 0.25, 0.04, 0.093)
    # A latched game board in the centre seat leaves four places free.
    box("Game tray", oak, (0, 3.635, 0.831), 0.592, 0.552, 0.082, 0.032)
    box("Nine by nine", ash, (0, 3.635, 0.877), 0.484, 0.486, 0.015)
    for i in range(-4, 5):
        box("Grid", dark, (0.052 * i, 3.635, 0.885), 0.002, 0.418, 0.002)
        box("Grid", dark, (0, 3.635 + 0.052 * i, 0.885), 0.418, 0.002, 0.002)
    for j, (x, y) in enumerate(
        [
            (2, 2),
            (-2, -2),
            (2, -2),
            (-2, 2),
            (-1, 1),
            (1, 0),
            (2, 0),
            (0, 0),
            (-2, 1),
            (-1, 2),
            (-3, 1),
            (-3, 2),
            (0, -1),
        ]
    ):
        knob(
            "Captive stone",
            bone if j % 2 else dark,
            (x * 0.052, 3.635 + y * 0.052, 0.897),
            0.022,
            0.022,
            (0, 0, 0),
        )
    for side in (-1, 1):
        for i in range(6):
            box(
                "Seam",
                bronze,
                (side * (0.35 + 0.258 * i), 3.327, 0.344),
                0.009,
                0.015,
                0.436,
            )
        box("Toe strip", warm, (side * 0.938, 3.324, 0.16), 1.812, 0.016, 0.012)
    for x in (-2.068, 2.068):
        slats(x, 4.12, 0.13, 2.634, 5, 0.048)
    lamp("Lake", (0, 3.904, 2.17), (0, 2.38, 1.015), 56, sky, 3.54, 0.6)
    lamp("Conversation", (0, 2.04, 2.54), (0, 3.76, 1.12), 89, honey, 3.5, 0.51)
    for x in (-1.745, 1.745):
        box("Reading return", oak, (x, 3.551, 2.671), 0.273, 1.088, 0.165, 0.058)
        box("Diffuser", warm, (x, 3.541, 2.58), 0.106, 0.812, 0.025)
    lamp("Cross aisle", (0, 0.9, 2.475), (0, 2.5, 1.014), 76, day, 3.96)


def care():
    room = deck(4)
    surfaces(
        room,
        {
            "Jacket wall": fog,
            "Jacket cap": fog,
            "Jacket end": fog,
            "Jamb": fog,
            "End panel": bone,
            "Pillow": linen,
            "Pad": bone,
            "Cross strap": pine,
            "Cot number": pine,
        },
    )
    for side in (-1, 1):
        for z in (1.194, 2.337):
            lamp(
                "Bedside",
                (side * 1.802, -3.449, z),
                (side * 1.845, -2.954, z - 0.497),
                6,
                honey,
                1.293,
                0.085,
            )
        lamp(
            "Care",
            (side * 1.338, -2.091, 2.446),
            (side * 0.925, -2.613, 0.94),
            46,
            day,
            1.963,
            0.32,
        )
    lamp("Examination", (0, -1.665, 2.25), (0, -2.828, 1.29), 22, sky, 1.15, 0.36)


def exercise():
    room = deck(5)
    surfaces(
        room,
        {
            "Wet cell": bone,
            "Door": blue,
            "Run deck": dark,
            "Floor cassette": fog,
            "Drawer": bone,
            "Acoustic liner": bone,
            "Window sill": ash,
        },
    )
    for o in list(room.all_objects):
        if o.name.startswith("Virtual window"):
            archive(o, 2)
    for side in (-1, 1):
        x = side * 1.49
        box("Running bay", pine, (x, -3.995, 1.47), 1.69, 0.141, 2.556, 0.069)
        box("Light reveal", white, (x, -3.807, 2.494), 1.44, 0.076, 0.042)
        for k in range(9):
            box(
                "Cadence mark",
                ochre if k % 4 == 0 else linen,
                (side * 1.978, -1.828 - k * 0.2, 0.275),
                0.066,
                0.019,
                0.012,
            )
        for z in (0.7, 0.938, 1.176):
            box("Air slot", dark, (x, -3.914, z), 1.128, 0.051, 0.157)
            for j in range(4):
                box("Fin", fog, (x, -3.874, z - 0.053 + j * 0.036), 1.071, 0.046, 0.017)
        lamp("Exercise", (x, -2.19, 2.597), (x, -3.356, 0.873), 98, sky, 1.42, 0.83)
    lamp("Gym bounce", (0, -0.897, 2.203), (0, -3.106, 1.314), 140, day, 4.36, 0.786)


def review_camera(name, deck, eye, target, lens):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    scene.collection.objects.link(cam)
    cam.location = Vector(eye) + Vector((0, 0, 3 * (1 - deck)))
    cam.rotation_euler = (
        (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    )
    data.clip_start = 0.025
    data.lens = lens
    return cam


review_camera("cabin", 2, (2.523, -1.426, 1.505), (1.677, -3.489, 1.364), 18)
review_camera("pillow", 2, (1.433, -2.66, 1.417), (2.29, -3.728, 1.297), 36)
review_camera("table", 3, (0.152, -0.865, 1.481), (0.04, -3.455, 1.28), 16)
review_camera("lounge", 3, (-0.946, 1.117, 1.597), (0, 3.713, 1.317), 20)
review_camera("ward", 4, (2.266, -1.587, 1.377), (0.387, -2.633, 1.237), 19)
review_camera("run", 5, (0.138, -0.89, 1.45), (0, -3.3, 1.29), 17)

quarters()
common()
care()
exercise()
flight()
workshop()
bpy.context.view_layer.update()
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.cycles.samples = 16
scene.cycles.device = "CPU"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Orion-Living.blend"), compress=True)
