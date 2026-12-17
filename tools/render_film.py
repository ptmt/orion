"""Orion R5 film plates. Run in Blender with the Integration R1 file open."""

import argparse, json, math, sys
from pathlib import Path
from math import sin, cos, tau
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from render_r5_layout import build_r5

parser = argparse.ArgumentParser()
parser.add_argument("shot", choices=["hangar", "orbit"])
parser.add_argument("--width", type=int, default=2560)
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--frames", type=int, nargs="+", default=[48])
parser.add_argument("--movie", action="store_true")
parser.add_argument("--save", action="store_true")
parser.add_argument("--cpu", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
ground = args.shot == "hangar"
out = ROOT / "renders" / args.shot
out.mkdir(exist_ok=True, parents=True)
s = build_r5(
    json.loads((ROOT / "docs/evidence/r5-layout/summary.json").read_text())["layout"]
)
s.name = "Orion / " + args.shot
nose = Vector((0, 4, 5.65)) if ground else Vector()
hab = Vector((-19.4, -5, 4)) if ground else Vector()
for ob in s.objects:
    if ob.type in ("LIGHT", "CAMERA") or ob.name.startswith("Hull stencil"):
        ob.hide_render = True
    elif ob.name.startswith(("Protected", "Service panel")):
        ob.location += hab
    elif ob.users_collection[0].name.startswith("01 | Physical") or ob.name.startswith(
        "R5 rim"
    ):
        ob.location += nose
    elif ground:
        ob.hide_render = True
    if ob.hide_render:
        ob.hide_set(True)


def finish(name, color, metal=0, rough=0.42, grain=0, glow=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if glow:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = glow
        m.cycles.emission_sampling = "NONE"
    if grain:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 6
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        for el, v in zip(ramp.color_ramp.elements, (0.55, 1.35)):
            el.color = (*(c * v for c in color), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.32
        bump.inputs["Distance"].default_value = 0.016
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], p.inputs["Normal"])
    return m


white = finish("Warm ceramic", (0.72, 0.69, 0.61), 0.22, 0.39, 8)
steel = finish("Satin titanium", (0.39, 0.43, 0.45), 0.8, 0.29, 14)
dark = finish("Carbon and cavity", (0.022, 0.031, 0.042), 0.38)
gold = finish("Foil", (0.68, 0.32, 0.073), 0.87, 0.32, 19)
red = finish("Vermilion", (0.76, 0.086, 0.016), 0.28)
tile = finish("Graphite sectors", (0.12, 0.145, 0.16), 0.45, 0.42, 3)
silver = finish("Pale ceramic", (0.46, 0.51, 0.53), 0.5, 0.4, 4)
finish("Diagnostic R5 rim", (0.18, 0.19, 0.2), 0.75)
for name, c in [
    ("Store casing A", (0.56, 0.51, 0.43)),
    ("Store casing B", (0.43, 0.39, 0.33)),
    ("Habitat warm sink / envelope only", (0.04, 0.084, 0.12)),
    ("SiC look / dark ribbed panel", (0.048, 0.06, 0.073)),
    ("SiC look / alternate panel", (0.069, 0.085, 0.097)),
]:
    finish(name, c, 0.52, 0.36, 9)

# Batch machined parts by finish to keep the scene responsive.
parts = {}


def solid(mat, points):
    verts, faces = parts.setdefault(mat, ([], []))
    i = len(verts)
    verts.extend(points)
    for face in [
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]:
        faces.append(tuple(i + j for j in face))


def box(mat, pos, size, a=0):
    x, y, z = pos
    u, v, w = [d / 2 for d in size]
    solid(
        mat,
        [
            (x + i, y + j * cos(a) - k * sin(a), z + j * sin(a) + k * cos(a))
            for k in (-w, w)
            for i, j in [(-u, -v), (u, -v), (u, v), (-u, v)]
        ],
    )


def radial(origin, x, r, a):
    return origin + Vector((x, r * cos(a), r * sin(a)))


def ring(origin, mat, x, depth, r1, r2, count=96, gap=0):
    for i in range(count):
        a = tau * i / count
        b = tau * (i + 1) / count
        solid(
            mat,
            [
                radial(origin, t, r, ang)
                for t in (x - depth / 2, x + depth / 2)
                for r, ang in [
                    (r1, a + gap),
                    (r2, a + gap),
                    (r2, b - gap),
                    (r1, b - gap),
                ]
            ],
        )


def lettering(body, pos, size, mat, rot=(math.pi / 2, 0, 0)):
    font = bpy.data.curves.new(body, "FONT")
    font.body = body
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = size
    font.space_character = 1.18
    font.extrude = 0.002
    o = bpy.data.objects.new(body, font)
    s.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = rot
    font.materials.append(mat)


for i in range(7):
    ring(
        nose,
        [tile, silver, tile, tile, silver, tile, steel][i],
        -0.526,
        0.06,
        0.47 + i * 0.52,
        0.978 + i * 0.52,
        12 * (i + 1),
        0.0025,
    )
ring(nose, steel, -0.54, 0.1, 0.38, 0.46)
ring(nose, dark, -0.24, 0.15, 4.09, 5)
ring(nose, silver, -0.34, 0.08, 4.14, 4.85, 72, 0.003)
ring(nose, gold, -0.3, 0.14, 4.88, 4.96)
for j in range(72):
    a = j * tau / 72
    for r in (4.24, 4.74):
        box(dark, radial(nose, -0.39, r, a), (0.035, 0.06, 0.06), a)
    box(red if j % 9 == 0 else steel, radial(nose, 0, 5, a), (0.54, 0.09, 0.39), a)
    if j % 9 == 0:
        box(red, radial(nose, -0.394, 4.49, a), (0.03, 0.46, 0.17), a)
for x in [20.52, 23.77]:
    ring(hab, gold, x, 0.16, 3, 3.085)
for x, m in [(18.5, steel), (18.39, dark), (18.32, gold), (18.24, steel)]:
    ring(hab, m, x, 0.1, 0.02 if m == dark else 0.82, 1.15)
for j in range(32):
    a = j * tau / 32
    box(steel, radial(hab, 18.16, 1, a), (0.07, 0.08, 0.08), a)
    for x in (20.78, 23.53):
        box(
            red if j % 8 == 0 else silver,
            radial(hab, x, 3.02, a),
            (0.29, 0.09, 0.55),
            a,
        )
    if j % 4:
        box(white, radial(hab, 22.16, 3, a), (2.32, 0.056, 0.552), a)
box(white, hab + Vector((22.12, -3.106, 0)), (2.57, 0.05, 0.68))
lettering("ORION", hab + Vector((22.12, -3.14, 0)), 0.48, dark)


def light(kind, pos, target, power, color, size):
    data = bpy.data.lights.new(kind, kind)
    data.energy = power
    data.color = color
    if kind == "AREA":
        data.size = size
    else:
        data.angle = size
    ob = bpy.data.objects.new(kind, data)
    s.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (
        (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    )


if ground:
    floor = finish("Epoxy", (0.17, 0.21, 0.23), 0.29, 0.24, 0.68)
    yellow = finish("Gantry", (0.88, 0.43, 0.045), 0.28, 0.4, 4)
    strip = finish("Fluorescent", (0.71, 0.86, 1), glow=8)
    lamp = finish("Work light", (1, 0.46, 0.12), glow=10)
    box(floor, (0, 0, -0.12), (90, 90, 0.24))
    box(tile, (17, 0, 9), (0.25, 65, 18))
    box(tile, (0, 19, 9), (60, 0.2, 18))
    box(dark, (0, 0, 17), (80, 80, 0.2))
    for i in range(-24, 20):
        box(steel, (16.82, i, 8), (0.15, 0.06, 16))
        box(steel, (i, 18.86, 8), (0.06, 0.15, 16))
        if i % 4 == 0:
            box(dark, (16.5, i, 8), (0.7, 0.44, 16))
            box(dark, (i, 18.5, 8), (0.44, 0.7, 16))
            for z in (5, 11, 14):
                box(strip, (16.8, i + 2, z), (0.14, 3.54, 0.18))
                box(strip, (i + 2, 18.7, z), (3.54, 0.14, 0.18))
            box(dark, (i, 0, 16), (0.38, 48, 0.85))
            box(strip, (i, 0, 15.55), (0.12, 42, 0.1))
            for z in (6, 12):
                box(steel, (15.4, i, z), (0.055, 0.055, 2))
    for z in (5.5, 11.5):
        box(dark, (16, 0, z), (1.6, 50, 0.29))
        for h in (0.56, 1):
            box(yellow, (15.4, 0, z + h), (0.05, 50, 0.045))
    box(yellow, (7, 0, 12.6), (1, 50, 1))
    lettering("04", (16.1, 2, 8.7), 3, white, (math.pi / 2, 0, -math.pi / 2))
    for x in (-5, -4.7, 9):
        box(yellow, (x, 0, 0.006), (0.08, 48, 0.012))
    for y in range(-20, 21, 4):
        box(dark, (0, y, 0.003), (45, 0.022, 0.006))
    for x, y, w, h in [(0, 4, 8, 0.56), (3, -5, 5, 0.81)]:
        for i in (-1, 1):
            box(yellow, (x + i * 1.35, y, 0.39), (0.34, w, 0.36))
            for j in (-1, 1):
                box(
                    dark,
                    (x + i * 1.35, y + j * (w / 2 - 0.28), 0.19),
                    (0.52, 0.46, 0.37),
                )
                box(yellow, (x + i * 1.35, y + j * 1.82, h + 0.34), (0.38, 0.38, h * 2))
                box(lamp, (x + i * 1.35, y + j * w / 2, 0.44), (0.2, 0.06, 0.09))
            box(steel, (x, y + i * 1.82, 0.58), (3.2, 0.35, 0.34))
            box(yellow, (x, y + i * 1.82, h * 2), (3.1, 0.42, 0.3))
    light("AREA", (-3, 6, 14), (0, 0, 3), 4400, (0.59, 0.78, 1), 9)
    light("AREA", (8, -3, 10), (0, -4, 4), 6200, (0.64, 0.82, 1), 7)
    light("AREA", (-9, -12, 6), (0, 2, 4), 2300, (1, 0.68, 0.39), 6)
    light("AREA", (-5, 15, 7), (0, 1, 4), 3600, (1, 0.74, 0.46), 4)
else:
    # Carry the outboard brake housings back to the shield and inner frame.
    for j in range(4):
        a = math.radians(30 + j * 90)
        box(steel, radial(nose, 1.35, 4.19, a), (2.42, 0.15, 0.22), a)
        box(steel, radial(nose, 2.4, 3.28, a), (0.18, 1.95, 0.18), a)
        box(gold, radial(nose, 1.27, 4.19, a), (0.32, 0.18, 0.25), a)
    light("SUN", (-18, -5, 20), (0, 0, 0), 8, (1, 0.92, 0.79), 0.0093)
    light("AREA", (23, -17, -24), (23, 0, 0), 10500, (0.32, 0.56, 1), 37)

for mat, (verts, faces) in parts.items():
    mesh = bpy.data.meshes.new(mat.name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(mat.name, mesh)
    s.collection.objects.link(obj)
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width = 0.009
    bevel.segments = 2
    bevel.limit_method = "ANGLE"

s.world = bpy.data.worlds.new("Stage")
s.world.color = (0.035, 0.051, 0.08) if ground else (0.002, 0.003, 0.006)
cam = bpy.data.objects.new("Dolly", bpy.data.cameras.new("Cinema"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.lens = 31 if ground else 40
cam.data.clip_end = 2000
if not ground:
    bpy.ops.mesh.primitive_plane_add()
    plate = bpy.context.object
    plate.name = "Pacific / NASA ISS036-E-036601"
    plate.parent = cam
    plate.rotation_euler.z = 0.4
    plate.visible_shadow = plate.visible_diffuse = plate.visible_glossy = False
    mat = finish("Pacific", (0, 0, 0), glow=1)
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ROOT / "references/iss036e036601.jpg"))
    plate.scale = (660, 660 * tex.image.size[1] / tex.image.size[0], 1)
    emission = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(tex.outputs[0], emission.inputs[0])
    tree.links.new(emission.outputs[0], tree.nodes.get("Material Output").inputs[0])
    plate.data.materials.append(mat)
s.frame_start = 1
s.frame_end = 96 if ground else 144
s.render.fps = 24
for frame in range(1, s.frame_end + 1):
    t = (frame - 1) / (s.frame_end - 1)
    if ground:
        cam.location = (-23 + 6 * t, -15 - 4 * t, 2 + 1.6 * t)
        focus = (1, -0.5, 5.05)
    else:
        a = -1.05 + 1.55 * t
        cam.location = (24 + 78 * sin(a), -78 * cos(a), 13 - 21 * t)
        focus = (26, 0, 0)
        plate.location = (-205 + 44 * t, -203, -800)
        plate.keyframe_insert("location", frame=frame)
    cam.rotation_euler = (
        (Vector(focus) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)

s.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.refresh_devices()
if not args.cpu and any(d.type == "METAL" for d in prefs.devices):
    prefs.compute_device_type = "METAL"
    for d in prefs.devices:
        d.use = d.type == "METAL"
    s.cycles.device = "GPU"
s.render.use_persistent_data = True
s.cycles.samples = args.samples
s.cycles.max_bounces = 4
s.view_layers[0].cycles.use_denoising = True
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.use_adaptive_sampling = False
s.render.resolution_x = args.width
s.render.resolution_y = round(args.width / 4.8) * 2
s.render.resolution_percentage = 100
s.render.film_transparent = False
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -1.25 if ground else -0.28
s.render.filepath = str(out) + "/"
s.frame_set(args.frames[0])
if args.save:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Orion.blend"))
if args.movie:
    bpy.ops.render.render(animation=True)
else:
    for frame in args.frames:
        s.frame_set(frame)
        s.render.filepath = str(out / f"still-{frame}.png")
        bpy.ops.render.render(write_still=True)
