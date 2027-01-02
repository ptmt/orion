"""Interior unit. Render the transfer tube, personal cameras and three seat views."""

import sys
from pathlib import Path
from math import pi, cos, sin, tau
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cast"))
from look import R, setup

OUT = R / "voyage29"
OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(R / "voyage25/decks.blend"), load_ui=False, use_scripts=False)
s = bpy.context.scene
s.timeline_markers.clear()
setup(s, hero=True)
s.render.use_overwrite = True
s.render.use_motion_blur = False
s.cycles.samples = 12
s.frame_set(53)
kai = s.objects["Crew 04"]
kai.name = "Kai Brooks"


def eyes(rig):
    return rig.matrix_world @ ((rig.pose.bones["eye.L"].head + rig.pose.bones["eye.R"].head) * 0.5)


def plate(name, p, at, mm, portrait=False, focus=None, near=0.02):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    s.collection.objects.link(cam)
    cam.location = p
    cam.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    data.lens = mm
    data.clip_start = near
    data.dof.use_dof = True
    data.dof.aperture_fstop = 5.6
    data.dof.focus_distance = (Vector(focus if focus is not None else at) - Vector(p)).length
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = (720, 1280) if portrait else (1920, 800)
    s.render.filepath = str(OUT / (name + ".png"))
    print(name, p, at, flush=True)
    if not Path(s.render.filepath).exists():
        bpy.ops.render.render(write_still=True)


def lamp(name, p, at, w, size, rgb):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = w
    d.color = rgb
    d.shape = "DISK"
    d.size = size
    o = bpy.data.objects.new(name, d)
    s.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o


def material(name, color, glow=0, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in (
        ("Base Color", (*color, 1)),
        ("Metallic", metal),
        ("Roughness", 0.34),
        ("Emission Color", (*color, 1)),
        ("Emission Strength", glow),
    ):
        b.inputs[k].default_value = v
    return m


def prop(m, edge=0):
    o = bpy.context.object
    o.data.materials.append(m)
    if edge:
        mod = o.modifiers.new("Edge", "BEVEL")
        mod.width = edge
        mod.segments = 3
    return o


def box(p, dims, m, edge=0.005):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = prop(m, edge)
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o


def ring(y, r, t, m):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r,
        minor_radius=t,
        major_segments=128,
        minor_segments=16,
        location=(0, y, 0),
        rotation=(pi / 2, 0, 0),
    )
    return prop(m)


def label(p, value, size, m):
    bpy.ops.object.text_add(location=p, rotation=(pi / 2, 0, 0))
    t = prop(m).data
    t.body = value
    t.align_x = t.align_y = "CENTER"
    t.size = size
    t.extrude = 0.0006


for name, rig, x in [
    ("link", kai, -1.9),
    ("flight", s.objects["Li Yan"], 0),
    ("nav", s.objects["Ilya"], 1.9),
]:
    plate(name, eyes(rig), (x * 0.7, -4.08, 1.51), 16, near=0.22)

lamp("Handset", (-1.65, -3.35, 1.57), eyes(kai), 3, 0.25, (1, 0.78, 0.61))
for name, f, x, z in [
    ("hello", 56, -1.72, 1.38),
    ("school", 118, -1.83, 1.28),
    ("sister", 8, -2.015, 1.46),
]:
    s.frame_set(f)
    eye = eyes(kai)
    plate(name, (x, -3.43, z), eye + Vector((0, 0.01, -0.065)), 29, True, eye)

# Kai's rear camera is at the station end. The optical axis runs along
# the transfer tube towards the forward D1 coaming. Y here is local depth.
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
setup(s, hero=True)
s.render.use_motion_blur = False
s.view_settings.exposure = -0.98
shell = material("Ceramic", (0.38, 0.425, 0.46), metal=0.42)
metal = material("Brushed alloy", (0.38, 0.415, 0.46), metal=0.9)
dark = material("Graphite", (0.016, 0.029, 0.045), metal=0.35)
red = material("Rescue orange", (0.95, 0.18, 0.018), metal=0.23)
light = material("Light strip", (0.72, 0.88, 1), 6)
green = material("Equalized", (0.14, 1, 0.6), 3)
ink = material("Lettering", (0.94, 0.955, 1), 0.43)
for i in range(24):
    a = tau * i / 24
    o = box(
        (1.06 * sin(a), -0.4, 1.06 * cos(a)),
        (0.276, 5.6, 0.055),
        shell if i % 6 else dark,
        0.011,
    )
    o.rotation_euler.y = a
    if i % 6 in (2, 4):
        for j in range(4):
            o = box(
                (1.023 * sin(a), -2.52 + j * 1.35, 1.023 * cos(a)),
                (0.028, 1, 0.012),
                light,
            )
            o.rotation_euler.y = a
for i in range(9):
    y = -3 + i * 0.625
    ring(y, 1.046, 0.031, metal)
    ring(y + 0.04, 1.048, 0.019, dark)
    for sign in (-1, 1):
        box((sign * 0.975, y, 0), (0.115, 0.055, 0.06), metal)
for sign in (-1, 1):
    box((sign * 0.915, -0.45, 0), (0.052, 5.48, 0.052), red, 0.024)
for y, r, t, m in [
    (1.97, 0.91, 0.106, dark),
    (1.88, 0.91, 0.024, red),
    (1.97, 0.78, 0.077, shell),
    (1.94, 0.701, 0.024, metal),
    (2.1, 0.69, 0.038, dark),
    (2.24, 0.704, 0.058, metal),
    (2.17, 0.69, 0.012, light),
]:
    ring(y, r, t, m)
for i in range(20):
    a = i * tau / 20
    o = box((0.793 * sin(a), 1.885, 0.793 * cos(a)), (0.11, 0.04, 0.05), metal)
    o.rotation_euler.y = a
    o = box(
        (0.793 * sin(a), 1.86, 0.793 * cos(a)),
        (0.018, 0.012, 0.02),
        green if i % 5 == 0 else dark,
    )
    o.rotation_euler.y = a
box((0, 1.79, 0.766), (0.9, 0.06, 0.182), dark, 0.015)
label((0, 1.754, 0.80), "ORION    /    D1", 0.084, ink)
label((0, 1.754, 0.724), "F O R W A R D     H A T C H", 0.036, green)
box((0, 3.54, 0), (4, 0.1, 4), dark)
for i in (-1, 1):
    box((i * 0.48, 3.3, 0), (0.06, 0.08, 2), red, 0.02)
for i in range(-4, 5):
    box((0, 3.34, i * 0.28), (0.94, 0.048, 0.045), metal, 0.02)
    box((0, 3.31, i * 0.28), (0.44, 0.057, 0.053), shell, 0.02)
lamp("Sill", (0.45, 0.37, 0.45), (0, 2, 0), 55, 0.5, (0.63, 0.8, 1))
lamp("Cabin", (-0.38, 2.52, 0.42), (0, 3.4, 0), 35, 0.5, (1, 0.57, 0.29))
lamp("Bridge", (-0.56, -2, 0.34), (0, 0.1, 0), 36, 0.5, (0.65, 0.78, 1))
plate("tube", (0, -2.72, 0.015), (0, 2, 0), 19)
plate("hatch", (-0.43, 0.58, 0.29), (0, 1.91, 0.69), 33)
travel = s.camera
travel.data.lens = 17
travel.rotation_euler = (pi / 2, 0, 0)
travel.data.dof.use_dof = False
s.render.resolution_percentage = 75
s.cycles.samples = 4
for f in range(72):
    travel.location = (0, -2.65 + f * 0.052, 0.02)
    s.render.filepath = str(OUT / "passage" / f"{f:04d}.png")
    if not Path(s.render.filepath).exists():
        bpy.ops.render.render(write_still=True)
s.cycles.samples = 12
s.render.resolution_percentage = 100
# Reverse side of the sealed inner door, seen by the last passenger.
bpy.ops.mesh.primitive_cylinder_add(
    vertices=128,
    radius=0.695,
    depth=0.16,
    location=(0, 2.11, 0),
    rotation=(pi / 2, 0, 0),
)
prop(shell, 0.026)
for r, m in [(0.6, metal), (0.57, dark), (0.32, metal), (0.28, dark)]:
    ring(2.025, r, 0.018, m)
box((0, 1.995, 0.43), (0.55, 0.05, 0.101), dark)
label((0, 1.96, 0.43), "STATION  04", 0.066, ink)
box((0, 1.965, 0), (0.44, 0.08, 0.105), red, 0.025)
for sign in (-1, 1):
    box((sign * 0.18, 1.92, 0), (0.06, 0.06, 0.058), metal, 0.02)
box((0, 1.995, -0.425), (0.46, 0.045, 0.112), dark)
label((0, 1.965, -0.425), "SEALED", 0.077, green)
plate("seal", (0.5, 0.26, -0.14), (0, 2, 0), 21)
