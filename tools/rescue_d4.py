"""Blender D4 rescue clearance study on the furnished H2 assembly."""

from pathlib import Path
import json
from math import hypot, pi

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidence/deck-briefs"
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def bounds(obj):
    evaluated = obj.evaluated_get(deps)
    points = [evaluated.matrix_world @ v.co for v in evaluated.to_mesh().vertices]
    evaluated.to_mesh_clear()
    return tuple((min(axis), max(axis)) for axis in zip(*points))


def sweep(box, delta, obstacles):
    region = [(lo + min(0, d), hi + max(0, d)) for (lo, hi), d in zip(box, delta)]
    return sorted(
        n
        for n, other in obstacles.items()
        if all(
            a < hi - 0.00001 and b > lo + 0.00001
            for (a, b), (lo, hi) in zip(region, other)
        )
    )


def envelope(p, size):
    return [(v - w / 2, v + w / 2) for v, w in zip(p, size)]


def move(p, q, size, obstacles):
    return sweep(envelope(p, size), Vector(q) - Vector(p), obstacles)


def translate(box, delta):
    return [(lo + d, hi + d) for (lo, hi), d in zip(box, delta)]


fixed = {}
doors = {-1: {}, 1: {}}
gates = {-1: {}, 1: {}}
for obj in scene.objects:
    if obj.type not in ("MESH", "CURVE", "FONT"):
        continue
    box = bounds(obj)
    side = 1 if obj.location.y > 0 else -1
    if obj.name.startswith(("Plug ", "Closed plug", "LATCHED")):
        doors[side][obj.name] = box
    elif obj.name.startswith("Gate proxy") and 29.5 < obj.location.x < 32.3:
        gates[side][obj.name] = box
    else:
        fixed[obj.name] = box

LENGTH, DEPTH, WIDTH = 1.80, 0.40, 0.60
STOW = (LENGTH, DEPTH, WIDTH)
FLAT = (DEPTH, LENGTH, WIDTH)
BASE = (1.84, 0.68, 0.16)
X = 30.9
Z = 2.10
angles = {-1: -pi / 2, 1: pi / 2}
drives = []
for side in (-1, 1):
    for title, p, size in [
        ("Slide rail", (29.79, side * 1.72, 0.97), (0.06, 1.94, 0.08)),
        ("Plug motor", (29.79, side * 1.22, 1.055), (0.14, 0.32, 0.08)),
    ]:
        body = envelope(p, size)
        hits = sweep(body, (0, 0, 0), fixed)
        drives.append(dict(name=title, position=p, size=size, hits=hits))
        fixed[f"{title} {side}"] = body
opened = dict(fixed)
motions = {}
entries = []
for side in (-1, 1):
    y = side * 2.2
    hits = set()
    for i, (name, box) in enumerate(
        sorted(gates[side].items(), key=lambda item: -item[1][0][0])
    ):
        obj = scene.objects[name]
        obj.scale.z *= 1.10 / 1.24
        box = list(box)
        box[1] = (y - 0.55, y + 0.55)
        drop = (32.17 - obj.location.x - 0.065 * i, 0, 0)
        hits.update(sweep(box, drop, opened))
        opened[name] = translate(box, drop)
        motions[name] = [(1, (0, 0, 0)), (20, drop)]
    parked = {}
    for name, box in doors[side].items():
        pull = (0, 0, -0.335)
        slide = (0, -side * 0.96, 0)
        hits.update(sweep(box, pull, opened))
        hits.update(sweep(translate(box, pull), slide, opened))
        parked[name] = translate(translate(box, pull), slide)
        motions[name] = [(1, (0, 0, 0)), (22, pull), (45, (0, -side * 0.96, -0.335))]
    opened.update(parked)
    entries.append(
        dict(
            side=side,
            motion_hits=sorted(hits),
            closed_hits=move(
                (X, y, 0), (X, y, Z), STOW, {**fixed, **doors[side], **gates[side]}
            ),
        )
    )


def transfer(source, target, height, obstacles):
    y, dest = source * 2.2, target * 1.84
    x = 32.3 - height
    # Pod and drive sled travel together. The sled stays in the aisle.
    checks = {}
    for title, size, z in (("pod", STOW, Z), ("sled", BASE, 1.67)):
        start = z - Z + 0.20
        checks[title + "_shaft"] = move(
            (21.9, y, start), (36.9, y, start), size, obstacles
        )
        checks[title + "_entry"] = move((X, y, start), (X, y, z), size, obstacles)
        checks[title + "_aisle"] = move((X, y, z), (X, dest, z), size, obstacles)
    diameter = hypot(LENGTH, DEPTH)
    checks["rotation"] = move(
        (X, dest, Z), (X, dest, Z), (diameter, diameter, WIDTH), obstacles
    )
    checks["lift"] = move((X, dest, Z), (x, dest, Z), FLAT, obstacles)
    checks["insert"] = move((x, dest, Z), (x, dest, 3.10), FLAT, obstacles)
    checks["ram"] = move(
        (X, dest, 1.775), (x, dest, 1.775), (0.12, 0.16, 0.05), obstacles
    )
    checks["extend"] = move(
        (x, dest, 1.775), (x, dest, 2.775), (0.12, 0.16, 0.05), obstacles
    )
    return dict(
        source=source,
        target=target,
        height_m=height,
        hits={k: v for k, v in checks.items() if v},
    )


cases = []
for source in (-1, 1):
    obstacles = dict(opened)
    # Replace the opposite parked assembly with the closed one.
    obstacles.update(doors[-source])
    obstacles.update(gates[-source])
    for target in (-1, 1):
        for height in (1.075, 2.235):
            cases.append(transfer(source, target, height, obstacles))
            obstacles[f"Occupied {target}/{height}"] = envelope(
                (32.3 - height, target * 1.84, 3.10), FLAT
            )

report = dict(
    pod_xyz_m=STOW,
    sled_xyz_m=BASE,
    drives=drives,
    entries=entries,
    transfers=cases,
    gate_span_m=1.10,
    plug_pull_m=0.335,
    plug_slide_m=0.96,
)
(OUT / "rescue.json").write_text(json.dumps(report, indent=2) + "\n")

# The animation shows two example transfers. All paths above use the full
# scene, including objects hidden for the review camera.
scene.frame_end = 330
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
collection = bpy.data.collections.new("D4  /  Rescue")
scene.collection.children.link(collection)


def material(name, color, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = glow
    return m


ink = material("Carbon", (0.014, 0.036, 0.059))
cyan = material("Beacon", (0.06, 0.91, 0.85), 2)
gold = material("Rescue", (0.96, 0.27, 0.025))
shell = material("Ceramic", (0.69, 0.8, 0.86))
glass = material("Canopy", (0.023, 0.16, 0.22))


def part(name, p, size, mat, parent=None, bevel=0.012):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=min(bevel, 0.43 * min(size)),
        segments=4,
        affect="EDGES",
    )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = parent
    obj.location = p
    return obj


def group(name):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_size = 0.08
    return obj


def key(obj, frame, p):
    obj.location = p
    obj.keyframe_insert(data_path="location", frame=frame)


for name, steps in motions.items():
    obj = scene.objects[name]
    origin = obj.location.copy()
    for frame, delta in steps:
        key(obj, frame, origin + Vector(delta))
        key(obj, 331 - frame, origin + Vector(delta))
    if name.startswith("LATCHED"):
        obj.data.body = "D4"

for drive in drives:
    part(drive["name"], drive["position"], drive["size"], gold)

for s, height, start in [(-1, 1.075, 46), (1, 2.235, 166)]:
    y, dest = s * 2.2, s * 1.84
    x = 32.3 - height
    pod = group("Sealed rescue pod")
    sled = group("Carrier drive")
    ram = part("Transfer ram", (0, 0, 0), (0.12, 0.16, 0.05), gold)
    part("Pod", (0, 0, 0.03), (1.80, 0.4, 0.54), shell, pod, 0.14)
    part("Lid", (0, 0, -0.17), (1.68, 0.37, 0.22), glass, pod, 0.09)
    for sign in (-1, 1):
        part("Clasp", (sign * 0.51, 0, -0.21), (0.085, 0.397, 0.18), gold, pod)
        part("Guide", (0, sign * 0.285, 0), (1.84, 0.065, 0.14), ink, sled)
        for end in (-1, 1):
            part(
                "Drive", (end * 0.79, sign * 0.285, 0), (0.23, 0.105, 0.16), gold, sled
            )
            part(
                "Light",
                (end * 0.79, sign * 0.285, -0.076),
                (0.12, 0.04, 0.008),
                cyan,
                sled,
            )
        part("Brace", (sign * 0.65, 0, 0), (0.07, 0.55, 0.09), shell, sled)
    part("Lift", (0, 0, 0), (1.82, 0.12, 0.14), ink, sled)
    part("Cross", (0, 0, -0.29), (0.17, 0.05, 0.018), cyan, pod)
    part("Cross", (0, 0, -0.29), (0.05, 0.17, 0.018), cyan, pod)
    # time, aisle position, sled depth, pod centre X, roll, extension
    for t, b, z, a, r, e in [
        (0, y, -0.23, X, 0, 0),
        (20, y, 1.67, X, 0, 0),
        (30, dest, 1.67, X, 0, 0),
        (55, dest, 1.67, X, angles[s], 0),
        (70, dest, 1.67, x, angles[s], 0),
        (85, dest, 1.67, x, angles[s], 1),
        (95, dest, 1.67, x, 0, 0),
        (102, dest, 1.67, X, 0, 0),
        (109, y, 1.67, X, 0, 0),
        (119, y, -0.23, X, 0, 0),
    ]:
        frame = start + t
        key(sled, frame, (X, b, z))
        key(ram, frame, (a, b, z + 0.105 + e / 2))
        ram.scale.z = 1 + e / 0.05
        ram.keyframe_insert(data_path="scale", frame=frame)
        if t <= 85:
            key(pod, frame, (a, b, z + 0.43 + e))
            pod.rotation_euler.z = r
            pod.keyframe_insert(data_path="rotation_euler", frame=frame)

for frame, name in [
    (1, "Locked"),
    (45, "Open"),
    (88, "Turn"),
    (131, "Lower"),
    (221, "Upper lift"),
    (251, "Upper"),
    (330, "Resealed"),
]:
    scene.timeline_markers.new(name, frame=frame)

# Cut away foreground hardware in the interior review view.
for obj in list(scene.objects):
    if obj.users_collection[0] == collection:
        continue
    if obj.type == "LIGHT":
        obj.hide_render = True
    elif obj.location.z < 1.50 or abs(obj.location.x - X) > 1.5:
        obj.hide_render = True
        obj.hide_set(True)
    else:
        obj.hide_render = False
        obj.hide_set(False)

rotation = Matrix(((0, -1, 0), (-1, 0, 0), (0, 0, -1))).to_euler()
cam = bpy.data.cameras.new("D4 section")
camera = bpy.data.objects.new("D4 section", cam)
collection.objects.link(camera)
camera.location = (X, 0, -5)
camera.rotation_euler = rotation
scene.camera = camera
cam.type = "ORTHO"
cam.ortho_scale = 6.66
for y in (-2, 2):
    lamp = bpy.data.lights.new("Softbox", "AREA")
    lamp.energy = 120
    lamp.size = 3
    light = bpy.data.objects.new("Softbox", lamp)
    collection.objects.link(light)
    light.location = (30.4, y, 0.6)
    light.rotation_euler = rotation
scene.render.resolution_x = 1440
scene.render.resolution_y = 720
scene.cycles.samples = 9
cam.clip_start = 6.50
scene.frame_set(243)
scene.render.filepath = str(OUT / "rescue.png")
bpy.ops.render.render(write_still=True)

# Front elevation through the trunks. Keep the two parked assemblies visible.
cam.clip_start = 5.60
for obj in scene.objects:
    if obj.name in motions or (
        obj.name in fixed
        and 29.5 < obj.location.x < 32.3
        and 0.6 < obj.location.z < 1.5
    ):
        obj.hide_render = False
        obj.hide_set(False)
for obj in collection.objects:
    if obj.type == "LIGHT":
        obj.location.z = -0.25
for frame, label in [(1, "closed"), (45, "open")]:
    scene.frame_set(frame)
    scene.render.filepath = str(OUT / f"rescue-{label}.png")
    bpy.ops.render.render(write_still=True)

# Cut through the near wall during the transfers, then restore the door view.
for frame, depth in [(45, 5.60), (46, 6.50), (285, 6.50), (286, 5.60)]:
    cam.clip_start = depth
    cam.keyframe_insert(data_path="clip_start", frame=frame)
scene.frame_set(45)
bpy.context.preferences.filepaths.save_version = 0
scene.render.filepath = "//rescue-preview/"
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
        area.spaces.active.shading.color_type = "MATERIAL"
bpy.ops.wm.save_as_mainfile(
    filepath=str(ROOT / "models/deck-briefs/Orion-D4-rescue.blend"), compress=True
)
