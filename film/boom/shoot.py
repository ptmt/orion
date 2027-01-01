"""Orion 15. The optical head rides on the spine, behind the bow screen."""

from pathlib import Path
import sys
from math import sin, cos, pi, tau
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "film" / d) for d in ("inserts", "motion", "outbound", "")]
import stage
from stage import scene as s, obj, paint, solid, tube, wire, text, light, key, X, Y
from camera_path import curve, ease, shot
from ship_library import link_ship

stage.OUT = ROOT / "renders/voyage15"
stage.OUT.mkdir(parents=True, exist_ok=True)
s.cycles.use_animated_seed = False
s.render.motion_blur_shutter = 0.44
parts = link_ship(s, ("01", "02", "03"), finishes=True)
shield = parts["01"].objects["Forward geometric screen"]
steel = paint("Titanium", (0.31, 0.33, 0.36), 0.79, 0.31, 55)
dark = paint("Graphite", (0.038, 0.052, 0.071), 0.68, 0.37, 32)
gap = paint("Gasket", (0.006, 0.009, 0.014), 0.2, 0.56)
white = paint("Ivory ceramic", (0.72, 0.68, 0.59), 0.34, 0.31, 21)
foil = paint("Thermal gold", (0.74, 0.324, 0.066), 0.85, 0.29, 5)
red = paint("Signal orange", (0.83, 0.118, 0.023), 0.28, 0.34)
blue = paint("Optical coating", (0.012, 0.053, 0.138), 0.86, 0.11)
rim = paint("Polished alloy", (0.51, 0.57, 0.6), 0.89, 0.22)
amber = paint("Indicator", (0.98, 0.28, 0.036), glow=3)
face = paint("A07 tiles", (0.049, 0.057, 0.061), 0.45, 0.49, 9)
shield.material_slots[0].material = face


def ring(parent, mat, x, ri, ro, depth, n=128):
    verts = []
    faces = []
    for i in range(n):
        a = tau * i / n
        for dx, r in [(-1, ri), (-1, ro), (1, ro), (1, ri)]:
            verts.append((x + dx * depth / 2, r * cos(a), r * sin(a)))
        for k in range(4):
            j = (k + 1) % 4
            faces.append((4 * i + k, 4 * i + j, 4 * ((i + 1) % n) + j, 4 * ((i + 1) % n) + k))
    mesh = bpy.data.meshes.new(mat.name)
    mesh.from_pydata(verts, [], [f[::-1] for f in faces])
    mesh.update()
    mesh.materials.append(mat)
    return obj(mat.name, mesh, (0, 0, 0), parent)


def strut(parent, a, b, r, m):
    axis = Vector(b) - Vector(a)
    tube(
        parent,
        m,
        (Vector(a) + Vector(b)) * 0.5,
        r,
        axis.length,
        axis.to_track_quat("Z", "Y").to_euler(),
        24,
    )


# The upper arc of the 96-sided screen. Retain the original flight face.
for i in range(12):
    r = 1 + i * 0.787
    ring(None, foil if i == 10 else gap, -0.014, r - 0.022, r + 0.022, 0.03, 192)
for i in range(-12, 13):
    p = obj("Sector", None, (0, 0, 0), rot=(tau * i / 48, 0, 0))
    solid(p, gap, (-0.024, 0, 5.08), (0.041, 0.045, 9.23))
    if i % 3 == 0:
        solid(p, steel, (-0.041, 0, 9.35), (0.05, 0.148, 0.39), 0.008)
    for j in (0, 1):
        rail = obj("Edge shoe", None, (0, 0, 0), p, (tau * (j + 0.5) / 96, 0, 0))
        solid(rail, dark, (0.11, 0, 9.723), (0.244, 0.614, 0.049), 0.008)
        solid(rail, steel, (0.165, 0, 9.749), (0.039, 0.601, 0.004))
        if i % 3 == 0 and j == 0:
            solid(rail, white, (0.091, 0, 9.75), (0.093, 0.422, 0.005))
for r, m in [(9.46, dark), (9.575, steel), (9.68, gap)]:
    ring(None, m, 0.235, r - 0.03, r + 0.03, 0.031, 192)

# Local z=0 coincides with the spine axis. A split saddle carries a
# rectangular telescopic column. The inner stage slides in a real void.
base = obj("L01 | Spine saddle", None, (4.8, 0, 0))
for x in (-0.68, 0.68):
    ring(base, steel, x, 1.28, 1.43, 0.32, 96)
    solid(base, dark, (x, 0, 1.47), (0.39, 1.02, 0.16), 0.03)
    for y in (-0.41, 0.41):
        tube(base, rim, (x, y, 1.565), 0.063, 0.08, n=6)
        strut(base, (x, y, 1.55), (0.55 * x, 0.725 * y, 3.8), 0.07, steel)
solid(base, dark, (0, 0, 1.62), (1.83, 0.78, 0.19), 0.04)


def box_tube(parent, z, h, w, t, mat):
    for sign in (-1, 1):
        solid(parent, mat, (sign * (w - t) / 2, 0, z), (t, w, h), 0.006)
        solid(parent, mat, (0, sign * (w - t) / 2, z), (w - 2 * t, t, h), 0.006)


box_tube(base, 4.2, 5.02, 0.66, 0.055, dark)
for z in [2, 3.2, 4.4, 5.6, 6.42, 6.66]:
    box_tube(base, z, 0.105, 0.76, 0.048, steel)
for side in [-1, 1]:
    solid(base, white, (side * 0.356, 0, 6.005), (0.045, 0.5, 0.61), 0.012)
    solid(base, red, (0, side * 0.346, 6.23), (0.52, 0.028, 0.17))
    tube(base, foil, (side * 0.44, 0, 4.18), 0.06, 5)
    solid(base, steel, (side * 0.44, 0, 6.63), (0.2, 0.19, 0.16), 0.018)
travel = 3.63
head = obj("L01 | Lift", None, (0, 0, 8.05), base)
solid(head, steel, (0, 0, -3.42), (0.514, 0.514, 4.38), 0.012)
for side in (-1, 1):
    for x in (-0.167, 0.167):
        solid(head, gap, (x, side * 0.26, -3.42), (0.05, 0.01, 4.34))
    for j in range(19):
        solid(head, dark, (0, side * 0.26, -1.47 - 0.181 * j), (0.094, 0.012, 0.08))
solid(head, dark, (0, 0, -1.182), (1.12, 2.4, 0.202), 0.054)
solid(head, steel, (0, 0, -1.047), (0.87, 2.32, 0.08), 0.018)
for side in (-1, 1):
    y = side * 1.092
    solid(head, white, (0, y, -0.485), (0.64, 0.212, 1.26), 0.072)
    solid(head, red, (0, side * 1.2, -0.68), (0.566, 0.014, 0.134))
    for m, dy, r, width in [
        (dark, 1.093, 0.439, 0.25),
        (steel, 1.227, 0.38, 0.06),
        (gap, 1.26, 0.322, 0.03),
        (foil, 1.28, 0.294, 0.035),
        (dark, 1.31, 0.234, 0.04),
    ]:
        tube(head, m, (0, side * dy, 0), r, width, Y, 64, 0.009)
    for k in range(10):
        a = tau * k / 10
        tube(head, rim, (0.348 * cos(a), side * 1.265, 0.348 * sin(a)), 0.021, 0.038, Y, 6)
    for x in (-0.21, 0.21):
        for z in (-0.49, -0.91):
            tube(head, steel, (x, side * 1.209, z), 0.033, 0.036, Y, 6)
    wire(
        head,
        foil,
        [[(0.25, y, -0.73), (0.49, y, -0.4), (0.56, y, 0.02), (0.43, y, 0.12), (0.372, y, 0.12)]],
        0.026,
    )

scope = obj("L01 | Beam director", None, (0, 0, 0), head)
tube(scope, dark, (0, 0, 0), 0.21, 2.02, Y)
for m, x, r, h in [
    (gap, 0.1, 0.757, 2.62),
    (white, 0.75, 0.808, 0.749),
    (red, 1.038, 0.819, 0.11),
    (steel, 1.171, 0.785, 0.089),
    (dark, 1.295, 0.726, 0.17),
    (foil, 1.397, 0.616, 0.07),
    (dark, 1.44, 0.558, 0.05),
    (steel, -0.023, 0.802, 0.624),
    (white, -0.614, 0.834, 0.48),
    (foil, -0.921, 0.811, 0.106),
    (dark, -1.049, 0.859, 0.125),
]:
    tube(scope, m, (x, 0, 0), r, h, X, 96, 0.011)
for j in range(36):
    a = obj("Thermal ribs", None, (0, 0, 0), scope, (tau * j / 36, 0, 0))
    solid(a, dark, (0.195, 0, 0.81), (0.31, 0.054, 0.072), 0.008)
    solid(a, steel, (1.299, 0, 0.747), (0.124, 0.026, 0.057), 0.004)
    solid(a, gap, (-0.61, 0, 0.837), (0.455, 0.01, 0.006))
    if j % 6 == 0:
        solid(a, foil, (-0.626, 0, 0.85), (0.576, 0.087, 0.033), 0.009)
        for x in (-0.809, -0.425):
            tube(a, dark, (x, 0, 0.873), 0.029, 0.022, n=6)
for side in [-1, 1]:
    solid(scope, dark, (0.661, side * 0.814, 0), (0.483, 0.047, 0.269), 0.01)
    if side < 0:
        text(scope, white, (0.661, -0.842, 0), "L 01", 0.135)
    for z in (0.35, 0.44):
        wire(
            scope,
            foil,
            [
                [
                    (0.31, 0.75 * side, z),
                    (0.47, 0.814 * side, z),
                    (0.94, 0.814 * side, z),
                    (1.12, 0.68 * side, z),
                ]
            ],
            0.017,
        )

# A recessed coated window, two sliding doors in the annular cassette.
tube(scope, blue, (-1.203, 0, 0), 0.451, 0.049, X, 128, 0.01)
for m, x, ri, ro, d in [
    (steel, -1.191, 0.451, 0.907, 0.161),
    (gap, -1.31, 0.916, 0.925, 0.095),
    (dark, -1.394, 0.398, 0.926, 0.096),
    (rim, -1.429, 0.906, 0.935, 0.069),
    (foil, -1.443, 0.401, 0.425, 0.014),
    (rim, -1.441, 0.441, 0.449, 0.013),
    (steel, -1.444, 0.77, 0.866, 0.02),
    (gap, -1.454, 0.598, 0.724, 0.025),
    (steel, -1.46, 0.57, 0.585, 0.011),
    (gap, -1.439, 0.49, 0.539, 0.02),
]:
    ring(scope, m, x, ri, ro, d)
doors = []
for side in [-1, 1]:
    leaf = obj("Cover | " + str(side), None, (-1.31, 0, 0), scope)
    doors.append(leaf)
    solid(leaf, steel, (0, side * 0.202, 0), (0.043, 0.404, 0.808), 0.002)
    solid(leaf, dark, (-0.025, side * 0.206, 0), (0.009, 0.384, 0.794))
    for j in range(-5, 6):
        solid(leaf, gap, (-0.031, side * 0.21, j * 0.068), (0.004, 0.36, 0.007))
    solid(leaf, red, (-0.032, side * 0.032, 0), (0.005, 0.029, 0.743))
for j in range(64):
    a = obj("Front bezel", None, (0, 0, 0), scope, (tau * j / 64, 0, 0))
    solid(a, dark, (-1.469, 0, 0.664), (0.037, 0.034, 0.107), 0.003)
    if j % 2 == 0:
        tube(a, gap, (-1.457, 0, 0.816), 0.038, 0.014, X, 32)
        tube(a, rim, (-1.477, 0, 0.816), 0.028, 0.04, X, 6, 0.002)
        tube(a, dark, (-1.497, 0, 0.816), 0.011, 0.008, X, 6)
    if j % 16 == 0:
        solid(a, amber, (-1.463, 0, 0.512), (0.027, 0.126, 0.024), 0.005)


def lift(f):
    return float(ease((f - 5) / 74) - ease((f - 186) / 70))


def opening(f):
    return float(ease((f - 100) / 39) - ease((f - 169) / 15))


for f in range(1, 265):
    key(head, f, location=(0, 0, 8.05 + travel * lift(f)))
    key(scope, f, rotation_euler=(0, 0.085 * (1 - ease((f - 47) / 42) + ease((f - 185) / 50)), 0))
    for leaf, side in zip(doors, (-1, 1)):
        key(leaf, f, location=(-1.31, side * 0.405 * opening(f), 0))

# Hard single sun and blue ship bounce. Short white reflection across the glass.
sun = light("Sun", (-22, -17, 27), (4, 0, 8), 5.4, (1, 0.84, 0.668), 2)
sun.data.type = "SUN"
sun.data.angle = 0.045
light("Cold edge", (7, 5, 14), (4, 0, 9), 2300, (0.46, 0.66, 1), 6, 1)
light("Panel return", (1, -6, 6), (4, 0, 9), 595, (0.54, 0.715, 1), 6, 3)
light("Barrel reflection", (-2, 3, 13), (3, 0, 11.68), 490, (0.99, 0.85, 0.66), 5, 0.18)
light("Rim bounce", (6, -4, 4), (0, 0, 9), 615, (1, 0.45, 0.21), 5, 2)
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.001, 0.0014, 0.002, 1)
from random import Random

rng = Random(15)
verts, faces = [], []
for i in range(5200):
    v = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
    r = 0.18 + 0.51 * rng.random() ** 9
    a = v.orthogonal().normalized()
    b = v.cross(a)
    faces.append(tuple(range(len(verts), len(verts) + 6)))
    verts.extend(v * 700 + r * (a * cos(j * tau / 6) + b * sin(j * tau / 6)) for j in range(6))
stars = bpy.data.meshes.new("Stars")
stars.from_pydata(verts, [], faces)
stars.materials.append(paint("Starlight", (0.44, 0.55, 0.72), glow=0.62))
starfield = obj("Sky", stars, (0, 0, 0))
starfield.visible_shadow = starfield.visible_glossy = starfield.visible_diffuse = False
glint = light("Window glint", (-1.3, 0.52, 12.05), (3.5, 0, 11.68), 0, (0.38, 0.71, 1), 0.29)
for f, power in [(159, 0), (163, 10), (166, 214), (168, 2), (169, 0)]:
    key(glint.data, f, energy=power)


def deploy(t):
    u = curve(t, 0, 0.085, 0.29, 0.88, 0.94, 1)
    eye = curve(u, (8.7, -13.7, 11.7), (7.7, -13.2, 9.3), (0.45, -10, 8.87), (-3.9, -8.7, 11.7))
    z = 8.05 + travel * lift(1 + 95 * t)
    point = curve(t, (2.86, 0, 7.63), (3, 0, 7.95), (3.3, 0, 12.35), (3.82, 0, 11.08))
    return eye, point, curve(t, -6, -5, 2.1, 1.9), (4, 0, z)


def aperture(t):
    u = curve(t, 0, 0.21, 0.76, 0.93, 1)
    eye = curve(
        u, (0.04, -2.14, 12.88), (0.53, -1.7, 12.11), (0.89, -0.48, 11.83), (1.11, -0.23, 11.52)
    )
    return (
        eye,
        (3.39, 0, 11.67),
        curve(t, 1.9, 1, -3.3),
        (3.32 + 0.25 * ease((t - 0.18) / 0.57), 0, 11.68),
    )


def retract(t):
    u = curve(t, 0, 0.064, 0.186, 0.76, 0.98, 1)
    eye = curve(
        u, (-2.01, -5.7, 12.86), (-3.3, -7.41, 12.62), (-9.8, -7.65, 10.05), (-14.6, -4.32, 7.75)
    )
    at = curve(u, (3.71, 0, 11.53), (3.32, 0, 11.84), (1.15, 0, 8.89), (0.02, 0, 8.97))
    focus = curve(ease((t - 0.52) / 0.36), (3.36, 0, 11.68), (0, 0, 9.73))
    return eye, at, curve(t, -3.3, -4, -1, 1), focus


shot("01  /  Above the rim", 1, 96, 32, 4, deploy)
shot("02  /  Aperture", 97, 168, 41, 2.8, aperture)
shot("03  /  Behind the shield", 169, 264, 36, 4, retract)
if not stage.args.proof:
    # Ship-relative mesh in the original outbound material stream. Exclude
    # subpixel fasteners and letterforms in the long shots.
    from hull import pack

    s.frame_set(1)
    pack(
        stage.OUT / "parked.bin",
        {o for o in base.children_recursive if o.type == "MESH" and max(o.dimensions) >= 0.12},
    )
stage.render("boom", 264)
