"""Orion film plates. Flybys 03 and 04 take the 115 m split scene, earlier shots use R1."""

import argparse, json, math, sys
from pathlib import Path
from math import sin, cos, tau
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


parser = argparse.ArgumentParser()
parser.add_argument(
    "shot", choices=["hangar", "shield", "orbit", "flyby", "flyby2", "flyby3", "flyby4"]
)
parser.add_argument("--width", type=int, default=2560)
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--frames", type=int, nargs="+", default=[48])
parser.add_argument("--movie", action="store_true")
parser.add_argument("--save", action="store_true")
parser.add_argument("--cpu", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
split = args.shot in ("flyby3", "flyby4")
revised = split or args.shot == "flyby2"
flyby = revised or args.shot == "flyby"
ground = args.shot in ("hangar", "shield")
out = (
    ROOT
    / "renders"
    / {
        "hangar": "habitat",
        "shield": "shield",
        "flyby": "flyby",
        "flyby2": "flyby2",
        "flyby3": "flyby3",
        "flyby4": "flyby4",
        "orbit": "wide-orbit",
    }[args.shot]
)
out.mkdir(exist_ok=True, parents=True)
if ground:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
elif split:
    s = bpy.context.scene
    if not s.objects.get("H1 habitat external shell"):
        raise ValueError("This shot requires models/split-layout/Orion-split-115.blend")
    s.objects["Envelope profile"].hide_set(True)
else:
    from render_r5_layout import build_r5

    s = build_r5(
        json.loads((ROOT / "docs/evidence/r5-layout/summary.json").read_text())[
            "layout"
        ]
    )
    # Reuse R5 fore structure and translate the complete aft bank as a unit.
    for ob in s.objects:
        if ob.hide_render:
            continue
        if (
            ob.type in ("LIGHT", "CAMERA")
            or ob.name.startswith(
                (
                    "Hull stencil",
                    "Protected",
                    "Service panel",
                    "R5 rim",
                    "R5 store",
                    "Common load",
                    "Axial service",
                )
            )
            or ob.users_collection[0].name.startswith("01 | Physical")
        ):
            ob.hide_render = True
            ob.hide_set(True)
        elif min((ob.matrix_world @ Vector(p)).x for p in ob.bound_box) > 25:
            ob.location.x += 14.3
s.name = "Orion / " + args.shot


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


def emit(name):
    collection = bpy.data.collections.new(name)
    s.collection.children.link(collection)
    if name == "Habitat":
        for obj in list(s.collection.objects):
            if obj.type == "FONT":
                collection.objects.link(obj)
                s.collection.objects.unlink(obj)
    for mat, (verts, faces) in parts.items():
        mesh = bpy.data.meshes.new(mat.name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(mat.name, mesh)
        collection.objects.link(obj)
        bevel = obj.modifiers.new("Edge highlights", "BEVEL")
        bevel.width = 0.009
        bevel.segments = 2
        bevel.limit_method = "ANGLE"

    parts.clear()


from film_hull import build

build(
    "split" if split else "orbit" if flyby else args.shot,
    box,
    ring,
    radial,
    lettering,
    light,
    finish,
    parts,
    emit,
)
if not ground:
    if not split:
        nose = Vector()
        # Carry the outboard brake housings back to the shield and inner frame.
        for j in range(4):
            a = math.radians(30 + j * 90)
            box(steel, radial(nose, 1.35, 4.19, a), (2.42, 0.15, 0.22), a)
            box(steel, radial(nose, 2.4, 3.28, a), (0.18, 1.95, 0.18), a)
            box(gold, radial(nose, 1.27, 4.19, a), (0.32, 0.18, 0.25), a)
    light(
        "SUN",
        (-10, 11, 20) if flyby else (-18, -5, 20),
        (0, 0, 0),
        8,
        (1, 0.92, 0.79),
        0.0093,
    )
    if flyby:
        light("AREA", (38, -28, -21), (32, 0, 0), 5200, (0.58, 0.74, 1), 44)
    light("AREA", (23, -17, -24), (23, 0, 0), 10500, (0.32, 0.56, 1), 37)

emit("High bay" if ground else "Flight structure")

s.world = bpy.data.worlds.new("Stage")
s.world.color = (0.035, 0.051, 0.08) if ground else (0.002, 0.003, 0.006)
cam = bpy.data.objects.new("Dolly", bpy.data.cameras.new("Cinema"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.lens = {
    "hangar": 32,
    "shield": 30,
    "flyby": 34,
    "flyby2": 34,
    "flyby3": 34,
    "flyby4": 34,
    "orbit": 43,
}[args.shot]
cam.data.clip_end = 2000
if flyby:
    sys.path.insert(0, str(ROOT))
    from film.environments import orbit
    from film.shots import flyby_01
    from film.geometry import hardware

    hardware.detail(box, ring, radial, lettering, finish, emit, parts, split=split)
    if revised:
        from film.shots import flyby_02
        from film.geometry import finishes

        if split:
            from film.shots import flyby_03
            from film.geometry import split_hull

            if args.shot == "flyby3":
                flyby_03.animate(s, cam)
        else:
            flyby_02.animate(s, cam)
        finishes.apply(s, box, ring, radial, emit, parts)
        if split:
            split_hull.dress(s, box, ring, radial, finish, emit, parts)
            if args.shot == "flyby4":
                from film.shots import flyby_04

                flyby_04.animate(s, cam)
    else:
        flyby_01.animate(s, cam)
    orbit.build(s, revised=revised)


else:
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
        if args.shot == "shield":
            cam.location = (-10 + 2 * t, -19, 15)
            focus = (0, 0, 0.22)
        elif ground:
            cam.location = (-14 + 2 * t, -32, 2.4)
            focus = (6, -1, 7.15)
        else:
            a = -1.05 + 1.55 * t
            cam.location = (34 + 96 * sin(a), -96 * cos(a), 17 - 25 * t)
            focus = (29, 0, 0)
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
if args.cpu:
    s.cycles.device = "CPU"
s.cycles.samples = args.samples
s.cycles.max_bounces = 4
s.view_layers[0].cycles.use_denoising = True
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.use_adaptive_sampling = False
s.render.resolution_x = args.width
s.render.resolution_y = (
    round(args.width / (3.6 if args.shot == "shield" else 4.4 if ground else 4.8)) * 2
)
s.render.resolution_percentage = 100
s.render.film_transparent = False
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -1.25 if ground else (-0.56 if revised else -0.28)
s.render.filepath = str(out) + "/"
s.frame_set(args.frames[0])
if args.save:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Orion.blend"))
if flyby and not args.movie:
    s.render.use_motion_blur = False
if args.movie:
    bpy.ops.render.render(animation=True)
else:
    for frame in args.frames:
        s.frame_set(frame)
        s.render.filepath = str(out / f"still-{frame}.png")
        bpy.ops.render.render(write_still=True)
