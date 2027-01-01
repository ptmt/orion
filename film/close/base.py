"""The fixed camera looks over the threshold of the second lunar airlock."""

from pathlib import Path
import sys
from math import cos, sin, tau, radians, tan
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from stage9 import scene, stage
from stage import solid, paint, wire, light, tube, render, Y

scene.render.use_motion_blur = False
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
scene.render.resolution_x, scene.render.resolution_y = 3072, 1728
cam = scene.camera
cam.data.lens = 18 / tan(radians(29.5))
cam.data.shift_x = 0.064
stage.aim(cam, (0, 5, 1.62 + 10 * tan(radians(6.4))))
scene.view_settings.exposure = -0.65
for o in scene.objects:
    if o.type == "LIGHT":
        o.data.energy *= 0.2 if o.location.x > 0 else 0.19
    if o.name.startswith("Airlock"):
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = 0.21
metal = paint("Titanium powder", (0.234, 0.246, 0.253), 0.73, 0.46, 132)
rubber = paint("Cable jacket", (0.013, 0.014, 0.017), 0.12, 0.66, 70)
liner = paint("Hatch", (0.405, 0.414, 0.388), 0.24, 0.49, 78)
foil = paint("Mylar", (0.403, 0.174, 0.046), 0.79, 0.335, 87)
yellow = paint("Walkway", (0.53, 0.239, 0.028), 0.34, 0.53, 87)
hot = paint("Service lamp", (1, 0.64, 0.34), glow=6)
red = paint("Mast head", (1, 0.08, 0.008), glow=9)
aqua = paint("Switch", (0.16, 0.69, 1), glow=4)
glass = paint("Fused quartz", (0.006, 0.026, 0.046), 0.68, 0.17)
rock = paint("Dust", (0.169, 0.171, 0.172), 0.08, 0.82, 13)


def rod(a, b, r, m=metal):
    v = Vector(b) - Vector(a)
    return tube(
        None, m, (Vector(a) + Vector(b)) * 0.5, r, v.length, v.to_track_quat("Z", "Y").to_euler(), 10
    )


def box(m, p, s, b=0):
    return solid(None, m, p, s, b)


def ring(x, y, z, r, th, m):
    wire(None, m, [[(x + r * cos(a), y, z + r * sin(a)) for a in np.linspace(0, tau, 49)]], th)


# Struts and service cable trays behind the reflector petals.
for x, y, s in [(-7.3, 17, 0.94), (4, 29, 0.65)]:
    p = Vector((x, y, 5.3 * s))
    n = Vector((0.56, 0.74, 0.38)).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)

    def back(a, r, d):
        r = float(r)
        return p + s * ((0.082 * r * r - d) * n + r * (u * cos(a) + v * sin(a)))

    for j in range(36):
        a, b = tau * j / 36, tau * (j + 1) / 36
        rod(back(a, 3.87, 0.084), back(a, 1.37, 0.56), 0.028, metal)
        rod(back(a, 1.37, 0.56), back(b, 1.37, 0.56), 0.032, metal)
        rod(back(a, 2.7, 0.45), back(b, 2.7, 0.45), 0.019, metal)
        for k in range(4):
            r = 1.36 + k * 0.615
            rod(back(a, r, 0.58 - 0.103 * k), back(a, r + 0.31, 0.064), 0.016, liner)
        if j % 3 == 0:
            rod(back(a, 1.38, 0.54), back(b, 0.46, 0.74), 0.063)
            wire(
                None, rubber, [[back(a + j * 0.0006, r, 0.14) for r in np.linspace(0.7, 3.7, 14)]], 0.027
            )
    for i in range(9):
        z = 0.86 + 0.32 * i
        for sign in (-1, 1):
            box(metal, (x + sign * 1.14, y - 0.26, z), (0.34, 0.61, 0.077), 0.017)
            box(rubber, (x + sign * 1.14, y - 0.59, z), (0.28, 0.029, 0.064))
    for j in range(3):
        q = x - 0.67 + j * 0.21
        wire(
            None,
            metal if j == 2 else rubber,
            [
                [
                    (q, y - 1.6, 0.64),
                    (q, y - 2.21, 0.17),
                    (q - 0.52, y - 4, 0.023),
                    (q - 1.2, y - 6, 0.022),
                    (q - 0.86, y - 10, 0.06),
                ]
            ],
            0.062,
        )
# Hatch dogs, pressurised window, louvre packs, hinges and ramp grilles.
for r, depth, m in [(0.35, 0.036, metal), (0.292, 0.022, rubber), (0.248, 0.018, liner)]:
    ring(8.1, 14.56, 1.83, r, depth, m)
tube(None, glass, (8.1, 14.56, 1.83), 0.238, 0.034, Y)
for i in range(20):
    a = tau * i / 20
    tube(None, liner, (8.1 + 0.326 * cos(a), 14.528, 1.83 + 0.326 * sin(a)), 0.015, 0.032, Y, 6)
for s in [-1, 1]:
    for j in range(4):
        z = 0.64 + j * 0.61
        box(metal, (8.1 + s * 0.71, 14.63, z), (0.28, 0.18, 0.124), 0.016)
        tube(None, rubber, (8.1 + s * 0.81, 14.614, z), 0.052, 0.252, n=16)
    for j in range(31):
        box(metal, (8.1 + s * 1.281, 14.92, 0.68 + 0.062 * j), (0.259, 0.15, 0.016))
    for i in range(9):
        box(rubber, (8.1 + s * 0.575, 14.66, 0.47 + i * 0.217), (0.038, 0.037, 0.103))
    for j in range(4):
        box(foil, (8.1 + s * 0.939, 14.67, 0.411 + j * 0.82), (0.04, 0.27, 0.68))
box(rubber, (7.11, 14.626, 1.48), (0.375, 0.11, 0.73), 0.04)
for j in range(3):
    box(aqua if j == 1 else metal, (7.11, 14.55, 1.68 - j * 0.17), (0.211, 0.031, 0.071))
box(rubber, (8.1, 14.78, 3.05), (1.72, 0.51, 0.236), 0.035)
box(hot, (8.1, 14.505, 3.02), (1.33, 0.034, 0.064))
for i in range(12):
    box(rubber, (7.57 + 0.097 * i, 14.69, 2.51), (0.061, 0.039, 0.159))
for j in range(4):
    for i in range(13):
        box(metal, (7.2 + i * 0.15, 14.46 - 0.31 * j, 0.39 - 0.097 * j), (0.035, 0.31, 0.024))
# The mast stands on the far side of the main path, clear of the optical axis.
for x, y, h in [(3.88, 16.3, 5.4), (-4.3, 38, 7.1), (12.8, 28.5, 8.24)]:
    for s in (-1, 1):
        rod((x + s * 0.21, y, 0), (x + s * 0.21, y, h), 0.042)
        rod((x, y, h * 0.78), (x + s * h * 0.52, y + h * 0.38, 0.04), 0.011, rubber)
        for j in range(10):
            rod((x + s * 0.21, y, h * j / 10), (x - s * 0.21, y, h * (j + 1) / 10), 0.018)
    rod((x, y, h * 0.68), (x, y, h + 0.87), 0.037)
    for z in [h - 0.19, h - 0.68]:
        rod((x - 0.81, y, z), (x + 0.81, y, z), 0.035)
        for sign in (-1, 1):
            tube(None, liner, (x + sign * 0.712, y, z + 0.23), 0.038, 0.76)
    tube(None, red, (x, y, h + 0.91), 0.046, 0.107)
    box(metal, (x, y, 0.77), (0.82, 0.781, 1.54), 0.041)
    box(rubber, (x, y - 0.414, 0.85), (0.69, 0.06, 0.849))
    for j in range(13):
        box(liner, (x, y - 0.464, 0.58 + 0.039 * j), (0.47, 0.013, 0.012))
# Foreground maintenance rail and equipment looms at the observer's feet.
for s in [-1, 1]:
    for j in range(5):
        x = s * (1.09 + 0.72 * j)
        y = -1.85 + 1.39 * j
        tube(None, metal, (x, y, 0.455), 0.045, 0.974)
        tube(None, rubber, (x, y, 0.81), 0.061, 0.12)
        for z in [0.54, 0.96]:
            rod((x, y, z), (x + s * 0.72, y + 1.39, z), 0.043, yellow if z > 0.8 else metal)
        for i in range(3):
            rod((x, y, 0.27 + 0.063 * i), (x + s * 0.72, y + 1.39, 0.27 + 0.063 * i), 0.029, rubber)
# Layered highlands with slant lighting and sparse rock fields.
ground = scene.objects["Ridge and regolith"]
from regolith import terrain

terrain(ground, rock)
for node in rock.node_tree.nodes:
    if node.type == "BUMP":
        node.inputs["Distance"].default_value = 0.023
# Equipment bays at the foot of the array and service lines across the airlock.
for j in range(5):
    q = -8.54 + j * 0.605
    box(rubber, (q, 15.408, 0.39), (0.543, 0.07, 0.63), 0.033)
    for k in range(10):
        box(metal, (q, 15.35, 0.17 + 0.047 * k), (0.462, 0.052, 0.026))
for j in range(4):
    x = 6.839 + j * 0.18
    wire(
        None,
        rubber if j != 2 else foil,
        [[(x, 14.735, 3.456), (x, 14.79, 3.856), (x, 15.86, 3.98), (8.3, 17.92, 3.92), (11, 18, 3.52)]],
        0.044,
    )
for j in range(5):
    x = 5.84 + j * 0.169
    tube(None, metal, (x, 16.4, 0.849), 0.079, 1.71)
    wire(
        None,
        rubber,
        [
            [
                (x, 16.4, 1.53),
                (x, 16.01, 2.1),
                (x, 15.42, 1.97),
                (x, 15, 0.082),
                (x - 2, 14, 0.034),
                (x - 3, 13, 0.04),
            ]
        ],
        0.035,
    )
# A sharp sidelight from the high outpost floodlights.
light("Tower", (-16, 9, 7), (0, 14, 0.2), 3540, (0.72, 0.83, 1), 0.47)
light("Valley", (72, 111, 34), (-12, 179, 3), 36000, (0.54, 0.64, 0.8), 2.7)
light("Door", (8.1, 13.89, 3.03), (8.1, 14.6, 0.546), 126, (1, 0.701, 0.426), 1.2, 0.1)
light("Array grazing", (-1.6, 15.2, 5.4), (-6.3, 16.4, 3.45), 249, (1, 0.689, 0.416), 0.69)
light("Approach", (-2, 8, 2.67), (-0.12, 26, 0.1), 410, (0.59, 0.78, 1), 0.34)
render("base", 1)
