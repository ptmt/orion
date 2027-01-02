"""Cut 30 interior photography. All time values are Blender frames at 24 fps."""

from math import pi, sin
from pathlib import Path
import sys
import json

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cast"))
from look import R, setup

OUT = R / "voyage30"
args = sys.argv[sys.argv.index("--") + 1 :]
proof = "--proof" in args
# Keep the original rig's contacts at 71 and 82. The first shot never reaches 64.
TAKES = {
    "still": (8, 63, 180),
    "signal": (61, 96, 144),
    "find": (161, 206, 180),
    "wait": (34, 79, 180),
    "place": (1, 84, 180),
    "offer": (1, 56, 180),
    "listen": (102, 149, 180),
    "reply": (34, 116, 180),
}


def paint(name, rgb, metal=0, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = 0.36
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = glow
    return m


def add(o, m, parent):
    o.parent = parent
    o.data.materials.append(m)
    return o


def block(p, size, m, radius=0.001, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = add(bpy.context.object, m, parent)
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if radius:
        bevel = o.modifiers.new("Edge", "BEVEL")
        bevel.width = radius
        bevel.segments = 4
    return o


def typeface(text, p, h, m, parent=None):
    bpy.ops.object.text_add(location=p, rotation=(pi / 2, 0, 0))
    d = add(bpy.context.object, m, parent).data
    d.body = text
    d.align_x = d.align_y = "CENTER"
    d.size = h
    d.extrude = 0.000045
    return d


def lamp(p, at, power, size, rgb):
    d = bpy.data.lights.new("Strip", "AREA")
    d.energy = power
    d.color = rgb
    d.shape = "RECTANGLE"
    d.size = size
    d.size_y = size * 0.23
    o = bpy.data.objects.new(d.name, d)
    s.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return d


def keys(obj, prop, pairs):
    for frame, value in pairs:
        setattr(obj, prop, value)
        obj.keyframe_insert(data_path=prop, frame=frame)


def camera(p, at, mm, stop, focus=None, slide=(0, 0, 0)):
    d = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, d)
    s.collection.objects.link(cam)
    s.camera = cam
    d.lens = mm
    d.clip_start = 0.008
    d.dof.use_dof = True
    d.dof.aperture_fstop = stop
    d.dof.aperture_blades = 9
    axis = (Vector(at) - Vector(p)).normalized()
    cam.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()
    for f in range(first - 1, last + 2):
        u = (f - first) / (last - first)
        cam.location = Vector(p) + Vector(slide) * u
        cam.keyframe_insert(data_path="location", frame=f)
    keys(
        d.dof,
        "focus_distance",
        [
            (
                f,
                (Vector(target) - Vector(p) - Vector(slide) * ((f - first) / (last - first))).dot(
                    axis
                ),
            )
            for f, target in (focus or [(first, at), (last, at)])
        ],
    )
    return cam


def pouch(p, angle, velocity, spin):
    # A heat-sealed flexible bag. The seam follows the pillow-shaped foil.
    root = bpy.data.objects.new("Ration", None)
    s.collection.objects.link(root)
    amber = paint("Apricot foil", (0.82, 0.155, 0.019), 0.33)
    cream = paint("Paper", (0.92, 0.79, 0.52))
    ink = paint("Ink", (0.014, 0.019, 0.022))
    vertices = []
    faces = []
    nx, nz = 48, 52
    for side in (-1, 1):
        for j in range(nz + 1):
            v = 2 * j / nz - 1
            for i in range(nx + 1):
                u = 2 * i / nx - 1
                puff = min(1, (1 - abs(u)) * 4, (1 - abs(v)) * 5) ** 0.65
                crimp = 0.0006 * sin(i * 2.7 + j * 0.17) * v**6
                wrinkle = 0.0015 * sin(18 * v + 6 * u) * u**4 + 0.001 * sin(20 * u - 3 * v) * v**4
                vertices.append((u * 0.073, side * (puff * (0.013 + wrinkle) + crimp), v * 0.085))
                k = len(vertices) - 1
                if i * j:
                    face = (k - nx - 2, k - nx - 1, k, k - 1)
                    faces.append(face if side < 0 else face[::-1])
    mesh = bpy.data.meshes.new("Foil")
    mesh.from_pydata(vertices, [], faces)
    o = add(bpy.data.objects.new("Dried fruit", mesh), amber, root)
    s.collection.objects.link(o)
    for poly in mesh.polygons:
        poly.use_smooth = True
    for sign in (-1, 1):
        block((0, 0, sign * 0.08), (0.146, 0.005, 0.011), amber, 0.0004, root)
        for i in range(-30, 31):
            block(
                (i * 0.00235, -0.0026, sign * 0.08), (0.0007, 0.00045, 0.009), amber, 0.0001, root
            )
    block((0, -0.0138, 0.005), (0.103, 0.0018, 0.077), cream, 0.00075, root)
    block((0, -0.01485, 0.022), (0.086, 0.0003, 0.0009), ink, 0, root)
    typeface("O R I O N     /     D 3", (0, -0.015, 0.031), 0.007, ink, root)
    typeface("APRICOTS", (0, -0.015, 0.006), 0.017, ink, root)
    typeface("D R I E D     /     6 0   g", (0, -0.015, -0.017), 0.006, ink, root)
    for f in range(first - 1, last + 2):
        dt = (f - first) / 24
        root.location = Vector(p) + Vector(velocity) * dt
        root.rotation_euler = Vector(angle) + Vector(spin) * dt
        for prop in ("location", "rotation_euler"):
            root.keyframe_insert(data_path=prop, frame=f)


def berth():
    # Keep the animated body in its original coordinates and bring the bedside
    # insert set to the hand. The index pad meets the top of the rail at 881 mm.
    for o in s.objects:
        o.hide_render = o.name not in {"Ilya", "body.002"}
    s.world = None
    metal = paint("Satin titanium", (0.32, 0.39, 0.45), 0.87)
    dark = paint("Graphite", (0.02, 0.031, 0.047), 0.43)
    cool = paint("Panel light", (0.52, 0.9, 1), glow=3)
    pad = paint("Bed", (0.1, 0.19, 0.17))
    red = paint("Orange", (0.79, 0.12, 0.02))
    block((2.15, -3.228, 0.8554), (0.92, 0.063, 0.052), metal, 0.008)
    block((2.15, -3.231, 0.816), (0.93, 0.065, 0.044), dark, 0.006)
    block((2.15, -3.15, 0.802), (0.95, 0.092, 0.103), pad, 0.016)
    block((2.147, -3.264, 0.815), (0.148, 0.003, 0.035), dark)
    typeface("D4    /    ILYA", (2.147, -3.266, 0.815), 0.017, cool)
    for x in (2.05, 2.25):
        block((x, -3.264, 0.815), (0.013, 0.004, 0.038), red)
    block((2.14, -2.8, 0.89), (1.6, 0.02, 0.8), dark)
    for i in range(10):
        block((1.7 + 0.09 * i, -2.813, 0.965), (0.045, 0.012, 0.007), cool)
    finger = (2.155, -3.226, 0.892)
    lamp((2.28, -3.08, 1.065), finger, 1.35, 0.17, (0.51, 0.79, 1))
    lamp((2.01, -3.41, 1.02), finger, 0.55, 0.18, (1, 0.55, 0.32))
    lamp((2.18, -3.54, 0.72), finger, 0.38, 0.31, (0.41, 0.7, 1))
    if name == "still":
        camera(
            (1.932, -3.34, 0.9),
            (2.149, -3.215, 0.896),
            66,
            6,
            [(8, (2.111, -3.25, 0.875)), (44, finger), (63, finger)],
        )
    if name == "offer":
        pouch(
            (1.942, -3.325, 0.894), (-0.22, 0.19, -0.1), (0.025, 0.01, 0.004), (0.03, -0.08, 0.04)
        )
        camera(
            (2.08, -3.79, 1.01),
            (2.06, -3.24, 0.864),
            47,
            3.5,
            [
                (1, (1.942, -3.325, 0.894)),
                (18, (1.96, -3.314, 0.894)),
                (45, (2.147, -3.264, 0.815)),
                (56, (2.147, -3.264, 0.815)),
            ],
            (0.042, 0, 0),
        )
    if name == "reply":
        camera(
            (2.060, -3.47, 0.926), (2.175, -3.215, 0.904), 66, 8, [(34, finger), (116, finger)]
        )


def galley():
    for o in s.collection.objects:
        if o.type not in {"LIGHT", "CAMERA"}:
            o.hide_render = True
    # Empty Ilya's place but leave the clipped cup and the familiar chair.
    for o in s.objects:
        if o.name.startswith(("Meal", "Bowl", "Spoon", "Portion", "Utensil")):
            o.hide_render = True
    pouch(
        (-0.795, 2.59, 3.982), (-0.12, -0.16, 3.05), (0.087, -0.044, 0.042), (0.015, 0.141, 0.06)
    )
    lamp((-0.63, 3.06, 4.39), (-0.8, 2.5, 4), 5, 0.41, (1, 0.75, 0.49))
    camera(
        (-0.58, 3.32, 4.07),
        (-0.72, 2.13, 4.048),
        39,
        3.5,
        [
            (1, (-0.795, 2.59, 3.982)),
            (28, (-0.695, 2.54, 4.03)),
            (65, (-0.804, 1.4, 4.05)),
            (84, (-0.804, 1.4, 4.05)),
        ],
        (-0.07, 0, 0),
    )


def listener():
    # Bed-level reverse. Keep the rig and its blink, lose the flight seat
    # and relight the face from the same two sides as the hand.
    rig = s.objects["Mara"]
    # Lean into the bedside sightline in free fall. The last few degrees
    # settle during the blink after the second knock.
    keys(
        rig,
        "delta_rotation_euler",
        [
            (102, (0.31, -0.17, 0)),
            (120, (0.31, -0.17, 0)),
            (138, (0.386, -0.21, 0)),
            (149, (0.386, -0.21, 0)),
        ],
    )
    s.frame_set(first)
    cast = set(rig.users_collection[0].all_objects)
    for o in s.objects:
        o.hide_render = o not in cast
    s.world = None
    eye = rig.matrix_world @ ((rig.pose.bones["eye.L"].head + rig.pose.bones["eye.R"].head) * 0.5)
    rear = paint("Bed alcove", (0.027, 0.057, 0.063), 0.43)
    strip = paint("Ward light", (0.52, 0.9, 1), glow=2)
    block(eye + Vector((0, 0.63, 0)), (2.4, 0.035, 1), rear, 0.02)
    for i in range(-9, 10):
        block(eye + Vector((i * 0.103, 0.6, 0.012)), (0.066, 0.008, 0.008), strip, 0.002)
    lamp(eye + Vector((0.29, 0.21, 0.23)), eye, 5, 0.34, (0.49, 0.77, 1))
    lamp(eye + Vector((-0.38, -0.37, 0.12)), eye, 3, 0.28, (1, 0.55, 0.3))
    lamp(eye + Vector((-0.05, -0.2, -0.34)), eye, 1.2, 0.26, (0.47, 0.76, 1))
    p = eye + Vector((0.09, -0.745, -0.19))
    target = eye + Vector((-0.049, 0, -0.059))
    focus = []
    for f in range(first, last + 1):
        s.frame_set(f)
        focus.append((f, rig.matrix_world @ rig.pose.bones["eye.L"].head))
    camera(p, target, 44, 4.5, focus, (0, 0.026, 0.008))


def flight():
    if name == "signal":
        # The desk contact pad is 6.1 mm higher than the bedside rail.
        s.objects["Ilya"].delta_location.z += 0.0061
        camera(
            (2.132, -3.54, 1.083), (2.179, -3.209, 0.911), 59, 9, [(61, (2.155, -3.22, 0.895))]
        )
        lamp((2.23, -3.06, 1.15), (2.158, -3.222, 0.902), 1, 0.21, (0.43, 0.79, 1))
        return
    rig = s.objects["Ilya" if name == "wait" else "Mara"]
    eye = rig.matrix_world @ ((rig.pose.bones["eye.L"].head + rig.pose.bones["eye.R"].head) * 0.5)
    offset = Vector((0.135, -0.46, 0.036) if name == "wait" else (-0.34, -0.32, -0.01))
    target = eye + Vector((-0.004 if name == "wait" else 0.019, 0, 0.001))
    focus = []
    for f in range(first, last + 1):
        s.frame_set(f)
        bone = rig.pose.bones["eye.L" if name == "wait" else "eye.R"]
        focus.append((f, rig.matrix_world @ bone.head + Vector((0, -0.01, 0))))
    camera(eye + offset, target, 72, 5.6, focus)
    spill = lamp(eye + Vector((0, -0.37, 0.07)), eye, 1, 0.26, (0.37, 0.74, 1))
    if name == "wait":
        keys(spill, "energy", [(34, 0.4), (65, 0.4), (73, 2.3)])
    else:
        keys(spill, "energy", [(161, 1.6), (201, 0.5)])


for name, (first, last, angle) in TAKES.items():
    if name not in args and "all" not in args:
        continue
    source = "mess" if name == "place" else "decks"
    bpy.ops.wm.open_mainfile(
        filepath=str(R / f"voyage25/{source}.blend"), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    setup(s, proof, True)
    s.timeline_markers.clear()
    r = s.render
    r.use_overwrite = True
    r.use_motion_blur = True
    r.motion_blur_shutter = angle / 360
    r.motion_blur_position = "CENTER"
    s.cycles.samples = 4 if proof else 16
    s.cycles.use_adaptive_sampling = False
    s.frame_start, s.frame_end = first, last
    s.frame_set(first)
    if name in {"still", "offer", "reply"}:
        berth()
    elif name == "listen":
        listener()
    elif name == "place":
        galley()
    else:
        flight()
    directory = OUT / ("proofs" if proof else "frames") / name
    directory.mkdir(exist_ok=True, parents=True)
    if not proof:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    for f in range(first, last + 1):
        if proof and f not in (
            {first, (first + last) // 2, last}
            | ({69, 71} if name in {"signal", "reply"} else set())
        ):
            continue
        s.frame_set(f)
        path = directory / f"{f:04d}.png"
        if not proof and path.exists() and path.stat().st_mtime > Path(__file__).stat().st_mtime:
            continue
        temp = path.with_suffix(".part.png")
        r.filepath = str(temp)
        assert "FINISHED" in bpy.ops.render.render(write_still=True)
        temp.replace(path)
    (directory / "settings.json").write_text(
        json.dumps(
            dict(
                first=first,
                last=last,
                lens=s.camera.data.lens,
                engine=r.engine,
                fps=r.fps,
                shutter=r.motion_blur_shutter,
                position=r.motion_blur_position,
                samples=s.cycles.samples,
                width=r.resolution_x,
                height=r.resolution_y,
            )
        )
    )
