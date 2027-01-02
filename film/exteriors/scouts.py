"""Restage the seven outbound camera moves using the launch vehicle and docking rig."""

import csv
from math import cos, sin, tan, radians, pi
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exposure import ROOT, WORK, FPS, WIDTH, HEIGHT, configure
from sets import SCOUTS, source_path

args = sys.argv[sys.argv.index("--") + 1 :]
shot = args[0]
assert shot in SCOUTS
with (ROOT / "renders/voyage28/edit.csv").open() as fh:
    row = next(r for r in csv.DictReader(fh) if r["reel"] == shot)
count = int(row["timeline_out"]) - int(row["timeline_in"])
bpy.ops.wm.open_mainfile(filepath=str(source_path("ignite")), load_ui=False, use_scripts=False)
s = bpy.context.scene
world = s.world
s.frame_set(60)
sys.path.insert(0, str(ROOT / "film/inserts"))
sys.argv[sys.argv.index("--") + 1 :] = ["--keep", "--metal"]
from capture import (
    scout,
    cradle,
    obj,
    key,
    light,
    tube,
    X,
    dark,
    steel,
    glass,
    black,
    paint,
    solid,
    cell,
)

s.world = world
configure(s)
s.frame_start, s.frame_end = 1, count
s.timeline_markers.clear()
s.view_settings.exposure = -0.28
cam = s.camera
cam.name = "Outbound | " + shot
cam.data.sensor_width, cam.data.sensor_fit = 36, "HORIZONTAL"
cam.data.clip_start, cam.data.clip_end = 0.03, 50000
cam.data.dof.use_dof = shot in ("unlock", "sweep", "slew", "extend")
cam.data.dof.aperture_fstop = 4
cam.data.dof.aperture_blades = 8
carrier = s.objects["Orion | reference frame"]
carrier.animation_data_clear()
carrier.location.x = 0
solo = shot in ("extend", "sweep", "slew")
sky = s.objects["Sky"]
sky.hide_render = False
sky.scale *= 24
sun = s.objects["Sun"]
direction = Vector((-0.18, -0.42, 0.89)).normalized()
sun.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
sun.data.energy, sun.data.angle = 5.4, 0.0093
fill = s.objects["Earthshine"]
fill.rotation_euler = Vector((-0.55, -0.22, -0.67)).to_track_quat("Z", "Y").to_euler()
fill.data.energy = 0.18
bpy.data.materials["Start ring"].node_tree.animation_data_clear()
for item in carrier.children_recursive:
    if item.name.startswith("Startup spill"):
        item.data.animation_data_clear()
    if solo or item.name.startswith("Docked scouts"):
        item.hide_render = True


def smooth(u, a=0, b=1):
    v = max(0, min(1, (u - a) / (b - a)))
    return v * v * (3 - 2 * v)


def view(frame, eye, aim, vfov, roll):
    eye, aim = Vector(eye), Vector(aim)
    rotation = (aim - eye).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(roll, 3, "Z")
    key(cam, frame, location=eye, rotation_euler=rotation.to_euler())
    cam.data.lens = 18 * HEIGHT / WIDTH / tan(radians(vfov) / 2)
    cam.data.dof.focus_distance = (aim - eye).length


def planet(x, y, radius):
    # Project the two concentric spheres through the actual rolled camera.
    focal = cam.data.lens * 1440 / 36
    ray = Vector((x - 720, 300 - y, -focal))
    centre = cam.location + cam.rotation_euler.to_matrix() @ ray.normalized() * 6000
    for name in ("Earth", "Air"):
        ob = s.objects[name]
        ob.animation_data_clear()
        ob.location = centre
        ob.scale = (6000 * radius / ray.length / 6371,) * 3
        ob.rotation_euler = (radians(22), 0, radians(-113))
        tree = ob.data.materials[0].node_tree
        bs = tree.nodes["Principled BSDF"]
        # Drive illumination of both ground and atmosphere with the ship's Sun.
        dot = tree.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        tree.links.new(tree.nodes["Geometry"].outputs["Normal"], dot.inputs[0])
        dot.inputs[1].default_value = direction if name == "Earth" else -direction
        day = tree.nodes.new("ShaderNodeMapRange")
        day.inputs["From Min"].default_value = -0.045 if name == "Earth" else -0.14
        day.inputs["From Max"].default_value = 1 if name == "Earth" else 0.33
        day.inputs["To Max"].default_value = 1.65 if name == "Earth" else 1.1
        tree.links.new(dot.outputs["Value"], day.inputs["Value"])
        tree.links.new(day.outputs[0], bs.inputs["Emission Strength"])
        bs.inputs["Base Color"].default_value = (0, 0, 0, 1)
        bs.inputs["Specular IOR Level"].default_value = 0


def objective(head):
    # A shallow spherical cap over the recessed objective. Keep a separate
    # absorbing aperture behind the coating so the highlights travel over it.
    tube(head, dark, (-0.504, 0, 0), 0.238, 0.007, X, 96, 0.002)
    tube(head, glass, (-0.51, 0, 0), 0.212, 0.006, X, 96, 0.002)
    tube(head, black, (-0.515, 0, 0), 0.169, 0.006, X, 96, 0.002)
    tube(head, glass, (-0.52, 0, 0), 0.14, 0.007, X, 96, 0.003)
    coat = paint("Objective | front coating", (0.12, 0.42, 0.66), 0.95, 0.055)
    tree = coat.node_tree
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.37
    tree.links.new(tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    tree.links.new(tree.nodes["Principled BSDF"].outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes["Material Output"].inputs[0])
    verts = [(-0.57, 0, 0)]
    faces = []
    for row in range(1, 25):
        radius = row * 0.245 / 24
        x = 0.08 - (0.65**2 - radius**2) ** 0.5
        for j in range(96):
            phi = 2 * pi * j / 96
            i = len(verts)
            nxt = i + 1 if j < 95 else i - 95
            verts.append((x, radius * cos(phi), radius * sin(phi)))
            faces.append((0, nxt, i) if row == 1 else (i - 96, nxt - 96, nxt, i))
    mesh = bpy.data.meshes.new("Objective | meniscus")
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.materials.append(coat)
    obj("Objective | meniscus", mesh, (0, 0, 0), head)


def rig(side):
    base = obj(
        "Scout mount", None, (0, 0, 0) if solo else (3.55, -8.36 * side, 1.85 * side), carrier
    )
    base.scale.y = side if not solo else 1
    body = scout(base, side)
    if solo and side < 0:
        body.scale.y = -1
    rails = (
        []
        if solo
        else cradle(
            base,
            side,
            count + 1 if shot == "escort" else 6 if shot == "unlock" else 0,
            releasing=True,
        )
    )
    head = obj("Optical gimbal", None, (-1.20, 0, 0), body)
    for part in list(body.children):
        if part != head and part.location.x < -0.90:
            part.parent = head
            part.location.x += 1.20
    arrays = [p for p in body.children_recursive if p.name.startswith("Folded array")]
    assert len(arrays) == 2
    if solo or shot == "wing":
        objective(head)
        for panel in arrays:
            for j in range(10):
                for k in range(4):
                    solid(
                        panel,
                        cell,
                        (-0.15 - j * 0.161, -0.324 + k * 0.216, -0.023),
                        (0.154, 0.208, 0.009),
                    )
        tube(body, dark, (-1.04, 0, 0), 0.235, 0.54, X, 64, 0.012)
        tube(body, steel, (-0.94, 0, 0), 0.25, 0.05, X, 64, 0.005)
    if not solo:
        light("Shield bounce", (-1.7, -2.1, 2.95), (0, 0, 0), 66, (0.35, 0.61, 1), 2, 0.35, base)
        light(
            "Service strip",
            (1.87, -0.38, 1.66),
            (0.45, 0, 0.65),
            38,
            (1, 0.61, 0.29),
            1.25,
            0.09,
            base,
        )
    if shot == "unlock":
        light(
            "Inspection lamp",
            (-2.3, -3.5, 0.96),
            (-0.32, -1, 0),
            128,
            (0.75, 0.87, 1),
            1.6,
            0.33,
            base,
        )
    if solo or shot == "wing":
        light(
            "Objective reflection",
            (-4.3, -1.7, 0.72),
            (-1.6, 0, 0),
            45,
            (0.68, 0.86, 1),
            1.2,
            0.13,
            body,
        )
        light("Hull reflection", (-3, -2, 1.8), (0, 0, 0), 105, (0.58, 0.74, 1), 3, 0.46, body)
    return side, body, head, arrays, rails


rigs = [rig(-1 if shot == "slew" else 1)]
if not solo:
    rigs.append(rig(-1))
for f in range(0, count + 2):
    u = (f - 1) / (count - 1)
    t = (f - 1) / FPS
    e = smooth(u)
    if shot == "escort":
        view(f, (-74, -100, 29), (35, 0, 0), 23, -0.087)
        key(carrier, f, location=(10 - 16 * u, 0, 0))
    elif shot == "unlock":
        view(f, (1.61, -12.85, 4.41), (3.34, -8.99, 1.85), 34, 0.08)
    elif shot == "launch":
        view(f, (-5 - 24 * e, -1 - 27 * e, 35 - 21 * e), (-4 * e, 0, 0), 32, -0.11)
    elif shot == "extend":
        view(f, (-3.8, -5.66, 1.24), (0, 0, 0), 44, 0.092)
    elif shot == "wing":
        view(f, (-52, -14, 11), (-13, 0, 0), 32, 0.093)
        key(carrier, f, location=(5 * u, 0, 0))
    elif shot == "sweep":
        view(f, (-3.48, -1.86, 0.67), (-1.31, -0.06, 0.04), 32, 0.157)
    else:
        view(f, (-3.76, -1.47, -0.55), (-1.31, -0.06, 0.04), 32, -0.16)
    for side, body, head, arrays, rails in rigs:
        unlocked = 0 if shot == "escort" else smooth(u, 0.06, 0.47) if shot == "unlock" else 1
        for rail in rails:
            key(rail, f, location=(0.49, 0, 0.527 + 0.35 * unlocked))
        opening = yaw = pitch = 0
        if shot == "unlock":
            key(body, f, location=(0, -1.4 * smooth(u, 0.51, 1), 0))
        elif shot == "launch":
            key(
                body,
                f,
                location=(
                    -17.68 * smooth(u, 0.25, 1),
                    -1.4 - 2.72 * smooth(u, 0, 0.49),
                    side * 2.52 * e,
                ),
            )
        elif shot == "extend":
            opening = smooth(u, 0.08, 0.82)
            yaw, pitch = 0.19 * smooth(u, 0.6, 1), 0.065 * opening
            key(body, f, rotation_euler=(0, 0, -0.12 + 0.28 * u))
        elif shot == "wing":
            opening, yaw = 1, 0.136
            radius = 10.8 + 3 * u
            key(body, f, location=(-20.55 - 11 * u, 8.36 - radius, side * (0.35 * radius - 1.85)))
        elif shot == "sweep":
            opening, yaw, pitch = 1, 0.16 + 0.56 * sin(t * 0.99), 0.23 * cos(t * 1.1)
        elif shot == "slew":
            opening, yaw, pitch = 1, 0.62 - 0.94 * smooth(u, 0.12, 0.65), 0.14 * e
        if opening or solo:
            for panel in arrays:
                key(panel, f, rotation_euler=(0, 0.1 + (pi / 2 - 0.1) * opening, 0))
            key(head, f, rotation_euler=(0, pitch, yaw), location=(-1.2 - 0.2 * opening, 0, 0))

s.frame_set(1)
if shot == "escort":
    planet(1196, 397, 59)
elif shot == "extend":
    planet(1194, 221, 92)
else:
    s.objects["Earth"].hide_render = s.objects["Air"].hide_render = True

dest = source_path("scout_" + shot)
dest.parent.mkdir(exist_ok=True, parents=True)
s.render.filepath = str(WORK / "frames" / dest.stem / "####")
if "--proof" in args:
    s.render.resolution_percentage = 50
    s.cycles.samples = 4
    for frame in args[args.index("--proof") + 1 :]:
        s.frame_set(int(frame))
        s.render.filepath = str(WORK / "proofs" / f"{shot}-{frame}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=True)
