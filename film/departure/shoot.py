"""Orion 21. The observer remains fixed in each take. Units are metres."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from math import sin, cos, pi, radians, asin, tau

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / "tools")]
OUT = ROOT / "renders/voyage21"
args = sys.argv[sys.argv.index("--") + 1 :]
take = args[0]
length = dict(release=168, ignite=96, alone=144, burn=86, stern=93, depart=132)[take]
test = "--proof" in args
day = take in ("release", "ignite")
bpy.ops.wm.open_mainfile(
    filepath=str(ROOT / "renders/voyage19/inspection.blend"),
    load_ui=False,
    use_scripts=False,
)
s = bpy.context.scene
s.frame_set(36)
cam = s.camera
sun = s.objects["Sun"]
sky = s.objects["Sky"]
for o in list(s.objects):
    if o.name == "M-17" or o.name.startswith("Open berth"):
        bpy.data.objects.remove(o, do_unlink=True)
for lamp in [o for o in s.objects if o.type == "LIGHT" and o != sun]:
    lamp.data.animation_data_clear()
    lamp.data.energy = 0
    tree = bpy.data.materials[lamp.name + " | diffuser"].node_tree
    tree.animation_data_clear()
    tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
s.frame_start, s.frame_end = 1, length
s.frame_set(1)
s.timeline_markers.clear()
r = s.render
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = (1152, 480) if day or take == "depart" else (1440, 600)
r.use_motion_blur = False
r.use_persistent_data = True
s.cycles.samples = 3 if day else (4 if take == "depart" else 10)
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.max_bounces = 3
s.cycles.device = "CPU"
if "--cpu" not in args:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"
bpy.context.preferences.filepaths.save_version = 0


def obj(name, data, pos=(0, 0, 0), parent=None):
    item = bpy.data.objects.new(name, data)
    s.collection.objects.link(item)
    item.parent = parent
    item.location = pos
    return item


def mat(name, color, metal=0, rough=0.4, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Color"].default_value = (*color, 1)
    p.inputs["Emission Strength"].default_value = glow
    return m


def mesh(name, verts, faces, m, parent=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(m)
    data.update()
    return obj(name, data, parent=parent)


def bar(name, a, b, rad, m, parent=None, n=12):
    a, b = Vector(a), Vector(b)
    normal = (b - a).normalized()
    u = normal.orthogonal().normalized()
    v = normal.cross(u)
    verts = [
        p + rad * (cos(tau * i / n) * u + sin(tau * i / n) * v)
        for p in (a, b)
        for i in range(n)
    ]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces.extend((tuple(reversed(range(n))), tuple(range(n, 2 * n))))
    return mesh(name, verts, faces, m, parent)


def block(name, p, size, m, parent=None):
    verts = [
        (p[0] + x * size[0] / 2, p[1] + y * size[1] / 2, p[2] + z * size[2] / 2)
        for z in (-1, 1)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    return mesh(
        name,
        verts,
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        m,
        parent,
    )


def look(eye, target, lens, roll=0):
    cam.name = take.title() + " | fixed"
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_matrix()
        @ Matrix.Rotation(roll, 3, "Z")
    ).to_euler()
    cam.data.lens = lens
    cam.data.clip_end = 40000
    bpy.context.view_layer.update()


def linear(data):
    a = data.animation_data
    for curve in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"


palette = [
    bpy.data.materials[k]
    for k in (
        "Graphite",
        "Titanium",
        "Gasket",
        "Thermal gold",
        "Signal orange",
        "Ivory ceramic",
        "Optical coating",
    )
]
dark, steel, black, gold, orange, white, blue = palette
for i, m in enumerate(palette):
    v = np.fromfile(OUT / f"berth{i}.bin", dtype="f").reshape(-1, 3)
    mesh("Docked scouts", v.tolist(), np.arange(len(v)).reshape(-1, 3).tolist(), m)
carrier = obj("Orion | reference frame", None)
for ob in list(s.objects):
    if ob.parent is None and ob not in (carrier, cam, sun, sky):
        ob.parent = carrier


# Retain the insulation, seams and bands of the assembly close-ups.
sys.path.insert(0, str(ROOT / "film/assembly"))
from yard import Yard

quilt = mat("Tank insulation", (0.55, 0.53, 0.50))
Yard.insulation(None, quilt, (0.61, 0.59, 0.56))
for ob in s.objects:
    if ob.name.startswith("Working fluid "):
        ob.material_slots[0].link = "OBJECT"
        ob.material_slots[0].material = quilt
for i in range(8):
    fin = s.objects[f"Radiator fin {i+1}"]
    v = fin.data.vertices
    a, b, c, d = [v[k].co.lerp(v[k + 4].co, 0.5) for k in range(4)]
    for j in range(8):
        bar("Panel divider", a.lerp(b, j / 7), d.lerp(c, j / 7), 0.059, dark, carrier)
    bar("Fin spar", d, c, 0.078, steel, carrier)
for i in range(48):

    def rim(x, r, k):
        return x, r * cos(k * tau / 48), r * sin(k * tau / 48)

    for x, radius in [(111, 3.26), (114.6, 3.24), (114.61, 2.14)]:
        bar(
            "Nozzle band",
            rim(x, radius, i),
            rim(x, radius, i + 1),
            0.064,
            steel,
            carrier,
        )
    if i % 2 == 0:
        bar(
            "Outlet joint",
            rim(114.61, 2.14, i),
            rim(114.61, 3.23, i),
            0.055,
            steel,
            carrier,
        )
    if i % 6 == 0:
        bar("Aft web", rim(111, 3.26, i), rim(114.6, 3.24, i), 0.11, white, carrier)
        bar(
            "Aft fiducial",
            rim(114.69, 2.98, i),
            rim(114.69, 2.98, i + 0.55),
            0.055,
            bpy.data.materials["Indicator"],
            carrier,
        )


def earth():
    # The yard background is at 1 unit/km and follows the observer origin.
    with bpy.data.libraries.load(
        str(ROOT / "renders/voyage10/limb.blend"), link=False
    ) as (source, dest):
        dest.objects = ["Earth", "Air"]
    theta = asin(6371 / 6791) + (0.073 if take == "release" else 0.018)
    pos = (
        cam.matrix_world
        @ Vector((-0.155 * sin(theta), -0.98791 * sin(theta), -cos(theta))).normalized()
    )
    nadir = (pos - cam.location).normalized()
    for ob in dest.objects:
        s.collection.objects.link(ob)
        ob.animation_data_clear()
        scale = 10 if take == "ignite" else 1
        ob.location = cam.location + nadir * 6791 * scale
        ob.scale *= scale
        ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False
        if ob.name == "Earth":
            for frame in (1, length):
                ob.rotation_euler = (
                    radians(70),
                    0,
                    radians(-100) + 0.00112 * (frame - 1) / 24,
                )
                ob.keyframe_insert("rotation_euler", frame=frame)
            linear(ob)
    bounce = bpy.data.lights.new("Earthshine", "SUN")
    bounce.energy = 0.38
    bounce.angle = 2.2
    bounce.color = (0.43, 0.62, 1)
    obj("Earthshine", bounce).rotation_euler = nadir.to_track_quat("Z", "Y").to_euler()
    sun.rotation_euler = Vector((-0.61, -0.52, 0.72)).to_track_quat("Z", "Y").to_euler()
    sun.data.energy = 5.1
    sun.data.color = (1, 0.89, 0.76)
    sky.hide_render = True


def station():
    base = obj("Orbital yard | service truss", None)
    base.matrix_world = cam.matrix_world @ Matrix.Rotation(-0.19, 4, "Z")
    # Array wing and a gimbal immediately outside the camera housing.
    glass = mat("Cell glass", (0.032, 0.068, 0.115), 0.56, 0.31)
    alloy = mat("Blanket frame", (0.6, 0.52, 0.39), 0.52, 0.38)
    trim = mat("Bus ribbons", (0.48, 0.16, 0.031), 0.72)
    panel = obj("Yard wing", None, (6.53, 1.1, -15), base)
    panel.rotation_euler = (0.26, -0.37, 0.05)
    for i in range(3):
        x = i * 1.63
        block("Backing", (x, 0, 0), (1.6, 10, 0.065), trim, panel)
        for k in range(6):
            for j in range(30):
                block(
                    "Solar cell",
                    (x - 0.65 + 0.26 * k, -4.78 + 0.33 * j, 0.04),
                    (0.249, 0.317, 0.015),
                    glass,
                    panel,
                )
        for side in (-0.8, 0.8):
            bar("Frame", (x + side, -5, 0.05), (x + side, 5, 0.05), 0.036, alloy, panel)
        for j in range(6):
            block("Tie", (x, j * 2 - 5, 0.073), (1.64, 0.065, 0.044), alloy, panel)
    for z in (-7.15, -7.76):
        for x in (3.15, 3.8):
            bar("Truss chord", (x, -3, z), (x, 4, z), 0.054, white, base)
        for j in range(11):
            a, b = (3.15, 3.8) if j % 2 else (3.8, 3.15)
            y = -3 + 0.65 * j
            bar("Diagonal", (a, y, z), (b, y + 0.65, z), 0.032, steel, base)
            bar("Strut", (a, y, z), (a, y, -14.91 - z), 0.035, steel, base)
            bar("Hinge", (a, y - 0.074, z), (a, y + 0.074, z), 0.083, alloy, base)
    for i in range(2):
        x = 3.09 + i * 0.11
        bar("Coolant", (x, -3, -7.05), (x, 4, -7.05), 0.038, gold if i else dark, base)
    bar("Gimbal", (3.5, 0, -7.2), (7.7, 0.9, -15), 0.19, dark, base)
    bar("Drive", (3.5, -0.35, -7.3), (3.5, 0.35, -7.3), 0.47, steel, base, 40)
    for y in (-0.37, -0.21, 0.19, 0.37):
        bar("Drive ring", (3.5, y, -7.3), (3.5, y + 0.04, -7.3), 0.49, gold, base, 40)
    bar("Axle", (3.5, 0, -7.3), (2.93, 0, -7.3), 0.26, black, base, 32)
    bar("Cap", (2.98, 0, -7.3), (2.91, 0, -7.3), 0.215, alloy, base, 32)


if day:
    if take == "release":
        look((172, -141, 24), (51, 0, -6), 32, -0.065)
        station()
    else:
        look((1760, -1040, 240), (53, 0, -1), 505, -0.104)
        annulus = mat("Start ring", (0.18, 0.57, 1))
        socket = annulus.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for f, power in [(1, 0), (24, 0), (27, 9), (34, 4.2), (96, 4.2)]:
            socket.default_value = power
            socket.keyframe_insert("default_value", frame=f)
        for i in range(48):
            bar(
                "Outlet",
                rim(114.72, 2.52, i),
                rim(114.72, 2.52, i + 1),
                0.093,
                annulus,
                carrier,
            )
            if i % 8 == 0:
                source = bpy.data.lights.new("Startup spill", "POINT")
                source.color = (0.19, 0.47, 1)
                source.shadow_soft_size = 0.14
                obj("Startup spill", source, rim(115.05, 2.52, i), carrier)
                for f, power in [(1, 0), (24, 0), (27, 14), (34, 6), (96, 6)]:
                    source.energy = power
                    source.keyframe_insert("energy", frame=f)
        cam.data.clip_end = 160000
    earth()
    for i in range(length):
        t = i / 24
        carrier.location.x = (
            12 - 14 * t
            if take == "release"
            else 26 - 14 * t - 0.5 * 0.980665 * max(t - 1, 0) ** 2
        )
        carrier.keyframe_insert("location", frame=i + 1)
    linear(carrier)
    s.view_settings.exposure = -0.14
else:
    from night import setup

    setup(sys.modules[__name__])

folder = OUT / ("proof" if test else "frames") / take
folder.mkdir(parents=True, exist_ok=True)
s.frame_set(1)
r.filepath = str(folder) + "/"
if not test:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (take + ".blend")))
frames = [1, length] if test else range(1, length + 1)
if len(args) > 1 and args[1] == "--proof" and len(args) > 2:
    frames = [int(i) for i in args[2:]]
# On the three locked, co-moving views, only light levels vary.
# Reuse identical exposures exactly. The motion takes render every frame.
from shutil import copyfile

held = {}
for f in frames:
    s.frame_set(f)
    r.filepath = str(folder / f"{f:04d}.png")
    if take in ("alone", "burn", "stern"):
        signature = tuple(o.data.energy for o in s.objects if o.type == "LIGHT")
        if signature in held:
            copyfile(held[signature], r.filepath)
            continue
        held[signature] = r.filepath
    bpy.ops.render.render(write_still=True)
