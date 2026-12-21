"""Reversible D2 concept. Run with Blender in background from the repo root."""

import json
from math import hypot, pi
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidence/deck-briefs"
design = json.loads((ROOT / "mission_design.json").read_text())["interior"]
H = design["clear_height_m"]
W, D = 3.39, 2.75
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new("Night")
sc.world.color = (0.009, 0.017, 0.031)
sc.render.engine = "CYCLES"
sc.cycles.samples = 8
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x = 1120
sc.render.resolution_y = 840
sc.render.resolution_percentage = 100
sc.frame_end = 240
sc.render.fps = 24
bpy.context.preferences.filepaths.save_version = 0


def material(name, color, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = glow
    return m


shell = material("Porcelain", (0.68, 0.75, 0.73))
slate = material("Deck", (0.15, 0.23, 0.27))
ink = material("Graphite", (0.014, 0.032, 0.049))
wood = material("Birch", (0.56, 0.31, 0.14))
teal = material("Woven teal", (0.016, 0.23, 0.25))
orange = material("Latch", (0.99, 0.23, 0.018))
lamp = material("Warm light", (1, 0.71, 0.37), 3)
signal = material("Telemetry", (0.13, 0.96, 0.93), 2)


def group(name):
    obj = bpy.data.objects.new(name, None)
    sc.collection.objects.link(obj)
    obj.empty_display_size = 0.05
    return obj


def box(name, p, size, mat, parent=None, r=0.012):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=min(r, 0.42 * min(size)),
        segments=3,
        affect="EDGES",
    )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(obj)
    obj.parent = parent
    obj.location = p
    return obj


def key(obj, t, p, roll=0):
    obj.location = p
    obj.rotation_euler.x = roll
    for field in ("location", "rotation_euler"):
        obj.keyframe_insert(data_path=field, frame=t)


# Local height runs from departure floor to braking floor.
for z, sign in [(0, -1), (H, 1)]:
    box("Deck slab", (W / 2, D / 2, z + sign * 0.063), (W + 0.2, D, 0.12), ink)
    for i in range(6):
        box(
            "Flush panel",
            ((i + 0.5) * W / 6, D / 2, z + sign * 0.021),
            (W / 6 - 0.009, D, 0.042),
            slate,
        )
    for x in (0.61, 1.39, 2.44):
        box("Inset track", (x, D / 2, z + sign * 0.009), (0.066, D, 0.016), ink)
        for y in (0.78, 2.055):
            box("Lock", (x, y, z + sign * 0.003), (0.06, 0.14, 0.006), orange)
    for x in (0.36, 2.65):
        box("Light strip", (x, D / 2, z + sign * 0.004), (0.033, D - 0.14, 0.008), lamp)
    box("Gantry way", (0.085, D / 2, z - sign * 0.065), (0.12, D, 0.09), slate)
    box("Rack", (0.145, D / 2, z - sign * 0.065), (0.014, D, 0.03), orange)
box("Partition", (-0.05, D / 2, H / 2), (0.10, D, H), slate)
box("Partition", (W + 0.05, D / 2, H / 2), (0.10, D, H), slate)
for i in range(14):
    box("Liner", ((i + 0.5) * W / 14, D + 0.04, H / 2), (W / 14 - 0.006, 0.08, H), wood)
for i in range(5):
    box("Locker", (3.125, 1.82, 0.28 + i * 0.56), (0.53, 1.86, 0.55), shell, r=0.035)
    box("Retainer", (3.12, 0.888, 0.28 + i * 0.56), (0.31, 0.02, 0.065), ink)
    box("Release", (3.23, 0.87, 0.28 + i * 0.56), (0.045, 0.018, 0.05), orange)
for z in (0.38, 2.42):
    for j in range(6):
        box("Vent", (3.36, 0.41, z + 0.04 * j), (0.045, 0.66, 0.017), ink)
for z in (0.87, 1.93):
    box("Diffuser", (1.52, 2.738, z), (2.18, 0.023, 0.04), lamp)
box("Recess", (1.53, 2.725, 1.4), (2.18, 0.05, 0.69), ink)
for i in range(31):
    box("Acoustic felt", (0.51 + 0.068 * i, 2.69, 1.4), (0.032, 0.026, 0.55), slate)
# A clear doorway is reserved in the open front wall.

mast = group("Shuttle")
head = group("Lift carriage")
box("Spine", (0, 0, 0), (0.14, 0.14, H - 0.24), ink, mast)
box("Lift screw", (0.073, 0, 0), (0.025, 0.055, H - 0.25), shell, mast)
for s in (-1, 1):
    box("Bogie", (0, 0, s * (H / 2 - 0.155)), (0.15, 0.32, 0.09), orange, mast)
    box("Guide", (0.07, s * 0.064, 0), (0.026, 0.023, H - 0.34), orange, mast)
box("Drive", (0, 0, 0), (0.11, 0.30, 0.28), orange, head, 0.035)
box("Sensor", (0, -0.15, 0), (0.08, 0.02, 0.075), ink, head)
box("Status", (0, -0.162, 0), (0.05, 0.01, 0.022), signal, head)
grip = box("Telescoping spindle", (0.325, 0, 0), (0.04, 0.10, 0.10), slate, head)
grip.location.x = 0.075

bed = group("Restrained bunk")
desk = group("Desk")
for module, length, level in [(bed, 2.23, 0.34), (desk, 1.14, 0.74)]:
    box("Rotary socket", (0.065, 0, 0), (0.13, 0.19, 0.16), orange, module)
    for x in ([0.18, 2.01] if module == bed else [0.18, 0.96]):
        box("Pedestal", (x, 0, -level / 2), (0.11, 0.14, level), slate, module)
        box("Catch", (x, 0, -level + 0.025), (0.145, 0.18, 0.05), orange, module)
    box(
        "Laminate",
        (length / 2, 0, 0),
        (length, 0.99 if module == bed else 0.72, 0.09),
        wood,
        module,
        0.033,
    )
box("Mattress", (1.115, 0, 0.117), (2.16, 0.94, 0.15), shell, bed, 0.07)
box("Cover", (0.88, 0, 0.202), (1.60, 0.924, 0.11), teal, bed, 0.052)
box("Pillow", (1.91, 0, 0.245), (0.44, 0.81, 0.14), shell, bed, 0.067)
for x in (0.47, 1.41):
    box("Restraint", (x, 0, 0.261), (0.062, 0.93, 0.018), ink, bed)
    box("Buckle", (x, -0.32, 0.273), (0.089, 0.12, 0.021), orange, bed)
box("Task panel", (0.59, 0, 0.05), (0.91, 0.53, 0.024), ink, desk)
for i in range(9):
    box(
        "Readout",
        (0.42, 0.18 - i * 0.04, 0.064),
        (0.30 + 0.09 * (i % 3), 0.015, 0.004),
        signal,
        desk,
    )
box("Control", (0.88, 0, 0.065), (0.16, 0.36, 0.006), teal, desk)

# One spindle. The module stays captured from pickup to the opposite stops.
for t, y, z, extension in [
    (1, 2.055, 0.34, 0),
    (14, 2.055, 0.34, 1),
    (94, 2.055, H - 0.34, 1),
    (104, 2.055, H - 0.34, 0),
    (126, 0.78, 0.74, 0),
    (136, 0.78, 0.74, 1),
    (216, 0.78, H - 0.74, 1),
    (226, 0.78, H - 0.74, 0),
    (240, 1.37, H / 2, 0),
]:
    key(mast, t, (0.116, y, H / 2))
    key(head, t, (0.26, y, z))
    grip.location.x = 0.075 + 0.0375 * extension
    grip.scale.x = 1 + 0.075 / 0.04 * extension
    for field in ("location", "scale"):
        grip.keyframe_insert(data_path=field, frame=t)
for obj, y, level, start in [(bed, 2.055, 0.34, 14), (desk, 0.78, 0.74, 136)]:
    for dt, z, angle in [
        (0, level, 0),
        (22, H / 2, 0),
        (58, H / 2, pi),
        (80, H - level, pi),
    ]:
        key(obj, start + dt, (0.43, y, z), angle)
    # Match the spindle's lift to the module before and after the roll.
    for dt in (22, 58):
        key(head, start + dt, (0.26, y, H / 2))
for frame, name in [
    (1, "Departure"),
    (54, "Roll bunk"),
    (104, "Bunk locked"),
    (176, "Roll desk"),
    (226, "Desk locked"),
    (240, "Braking"),
]:
    sc.timeline_markers.new(name, frame=frame)


def point(obj, target):
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def softbox(p, target, energy, color):
    data = bpy.data.lights.new("Softbox", "AREA")
    data.energy = energy
    data.color = color
    data.size = 2.4
    obj = bpy.data.objects.new("Light", data)
    sc.collection.objects.link(obj)
    obj.location = p
    point(obj, target)


softbox((1.1, -1.4, 2.6), (1.6, 1.7, 1), 145, (0.86, 0.94, 1))
softbox((2.3, 1.3, 2.7), (1.5, 2, 0.4), 42, (1, 0.79, 0.60))
softbox((0.4, 0.4, 0.15), (2, 2, 2.5), 39, (0.54, 0.9, 1))
bpy.ops.object.camera_add(location=(3.07, -5.45, 2.67))
camera = sc.camera = bpy.context.object
point(camera, (1.695, 0.35, 1.31))
camera.data.lens = 46
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
        area.spaces.active.shading.color_type = "MATERIAL"

if "--preview" in sys.argv:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = False
    sc.display.render_aa = "5"
    sc.render.resolution_percentage = 75
    sc.render.filepath = "/tmp/orion-d2/frame-"
    bpy.ops.render.render(animation=True)
else:
    sc.frame_set(54)
    sc.render.filepath = "//d2-preview/"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "models/deck-briefs/Orion-D2-changeover.blend"),
        compress=True,
    )
    for frame, phase in [(1, "departure"), (54, "roll"), (240, "braking")]:
        sc.frame_set(frame)
        sc.render.filepath = str(OUT / f"d2-{phase}.png")
        bpy.ops.render.render(write_still=True)
