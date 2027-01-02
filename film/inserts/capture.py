"""Last 1.4 metres of the return. Same ship axes and clock as the outbound cut."""

import sys
from pathlib import Path
from math import pi, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
from stage import ROOT, scene, obj, solid, tube, text, wire, paint, key, camera, light, render, X, Y, bpy

steel = paint("Lathed Ti", (0.43, 0.46, 0.49), 0.85, 0.28, 155)
alloy = paint("Bead blast", (0.32, 0.35, 0.37), 0.72, 0.45, 80)
brass = paint("Passivated", (0.63, 0.32, 0.094), 0.8, 0.29, 86)
black = paint("Carbon", (0.013, 0.018, 0.024), 0.42, 0.36, 90)
dark = paint("Gunmetal", (0.056, 0.073, 0.095), 0.69, 0.33, 75)
ivory = paint("Insulation", (0.73, 0.69, 0.58), 0.29, 0.4, 110)
red = paint("Rescue orange", (0.84, 0.125, 0.014), 0.31, 0.32, 90)
blue = paint("Cobalt", (0.028, 0.21, 0.56), 0.36, 0.27, 90)
glass = paint("Coated objective", (0.012, 0.066, 0.136), 0.86, 0.085)
cell = paint("Solar wafer", (0.021, 0.054, 0.106), 0.68, 0.23, 40)
white = paint("Index", (0.9, 0.87, 0.72), 0.13)
amber = paint("Approach", (1, 0.23, 0.024), glow=5)
green = paint("Secure", (0.045, 1, 0.62), glow=6)

# The back of the shield is x=.2. Keep the actual trusswork behind the rails.
sys.path.insert(0, str(ROOT / "film"))
from ship_library import link_ship

if "Orion | reference frame" not in scene.objects:
    link_ship(scene, ("01", "02"))


def screw(p, x, y, z, r=0.018):
    tube(p, black, (x, y, z), r * 1.23, 0.006, Y, 24)
    tube(p, steel, (x, y - 0.005, z), r, 0.011, Y, 24, 0.002)
    tube(p, black, (x, y - 0.011, z), r * 0.53, 0.002, Y, 6)


def ring(p, mat, z, outer, inner, h):
    # Open socket with an actual bore for the pin.
    parts = [
        (r, zz)
        for r, zz in [(outer, z - h / 2), (outer, z + h / 2), (inner, z + h / 2), (inner, z - h / 2)]
    ]
    verts = [(r * cos(j * pi / 32), r * sin(j * pi / 32), zz) for j in range(64) for r, zz in parts]
    fs = [
        (4 * j + k, 4 * ((j + 1) % 64) + k, 4 * ((j + 1) % 64) + (k + 1) % 4, 4 * j + (k + 1) % 4)
        for j in range(64)
        for k in range(4)
    ]
    m = bpy.data.meshes.new("Bushing")
    m.from_pydata(verts, [], fs)
    m.materials.append(mat)
    o = obj("Bushing", m, (0, 0, 0), p)
    bevel = o.modifiers.new("Lead in", "BEVEL")
    bevel.width, bevel.segments = 0.003, 3


def scout(base, side):
    unit, band = ("01", red) if side == 1 else ("02", blue)
    body = obj("Scout " + unit, None, (0, 0, 0), base)
    solid(body, black, (0, 0, 0), (1.67, 1.02, 0.88), 0.095)
    solid(body, ivory, (0.014, -0.51, 0), (1.46, 0.06, 0.747), 0.024)
    solid(body, band, (-0.45, -0.543, 0), (0.19, 0.012, 0.729), 0.004)
    solid(body, black, (0.115, -0.544, 0.12), (0.713, 0.013, 0.176), 0.009)
    text(body, white, (0.115, -0.552, 0.12), "SCOUT   " + unit, 0.102).scale.x = side
    for i in range(13):
        solid(body, dark, (-0.185 + i * 0.053, -0.546, -0.122), (0.033, 0.023, 0.161), 0.008)
    for x in [-0.65, -0.29, 0.661]:
        for z in [-0.31, 0.31]:
            screw(body, x, -0.54, z)
    for j in range(2):
        wire(
            body,
            [brass, black][j],
            [
                [
                    (-0.36, -0.55, -0.26),
                    (0.17, -0.63, -0.31 + j * 0.04),
                    (0.67, -0.59, -0.3 + j * 0.04),
                    (0.89, -0.35, -0.19),
                ]
            ],
            0.013,
        )
    # Retracted telescope, threaded barrel, nested light traps and lens.
    for x, r, h, mat in [
        (-0.93, 0.305, 0.32, dark),
        (-1.30, 0.386, 0.61, black),
        (-1.08, 0.401, 0.064, steel),
        (-1.51, 0.398, 0.036, brass),
        (-1.593, 0.392, 0.046, alloy),
        (-1.62, 0.354, 0.032, black),
    ]:
        tube(body, mat, (x, 0, 0), r, h, X, 96, 0.006)
    for j in range(7):
        tube(body, dark, (-1.143 - j * 0.049, 0, 0), 0.401, 0.021, X, 96, 0.004)
        tube(body, brass if j == 2 else dark, (-1.64 - j * 0.007, 0, 0), 0.334 - 0.014 * j, 0.008, X, 96)
    tube(body, glass, (-1.69, 0, 0), 0.246, 0.02, X, 96, 0.009)
    for i in range(24):
        a = i * pi / 12
        tube(body, steel, (-1.618, 0.371 * cos(a), 0.371 * sin(a)), 0.01, 0.018, X, 6)

    for s in (-1, 1):
        up = obj("Trunnion", None, (0, 0, 0), body)
        up.scale.z = s
        solid(up, ivory, (0, 0, 0.454), (1.48, 0.93, 0.055), 0.016)
        solid(up, band, (-0.45, 0, 0.483), (0.19, 0.9, 0.008))
        tube(up, alloy, (0, -0.483, 0.388), 0.048, 1.69, X)
        for x in (-0.68, 0.67):
            tube(up, dark, (x, -0.483, 0.388), 0.06, 0.08, X)
        tube(up, black, (0.76, -0.48, 0.44), 0.067, 0.168)
        tube(up, alloy, (0.944, 0, 0.2), 0.192, 0.234, X)
        tube(up, dark, (1.13, 0, 0.2), 0.147, 0.172, X)
        tube(up, black, (1.217, 0, 0.2), 0.124, 0.016, X)
        # Folded array extends toward the optic, clear of the capture pin.
        panel = obj("Folded array", None, (0.22, 0, 0.46), up, (0, 0.10, 0))
        tube(panel, alloy, (0, 0, 0), 0.081, 0.68, Y)
        solid(panel, dark, (-0.906, 0, 0), (1.742, 0.886, 0.041), 0.014)
        for j in range(10):
            for k in range(4):
                solid(panel, cell, (-0.15 - j * 0.161, -0.324 + k * 0.216, 0.023), (0.154, 0.208, 0.009))
        for y in [-0.45, 0.45]:
            solid(panel, steel, (-0.9, y, 0), (1.78, 0.018, 0.063), 0.005)
        solid(panel, brass, (-1.78, 0, 0), (0.03, 0.92, 0.063), 0.006)
        for z, r, h, mat in [
            (0.49, 0.138, 0.025, dark),
            (0.515, 0.108, 0.032, brass),
            (0.557, 0.068, 0.072, steel),
            (0.56, 0.069, 0.009, black),
            (0.595, 0.064, 0.012, brass),
        ]:
            tube(up, mat, (0.49, 0, z), r, h, bevel=0.003)
    return body


def cradle(base, side, lock_frame=None, *, releasing=False):
    solid(base, black, (0, 0.875, 0), (2.38, 0.22, 1.66), 0.063)
    solid(base, alloy, (0, 0.751, 0), (2.24, 0.058, 1.56), 0.018)
    solid(base, dark, (0, 0.701, 0), (2.07, 0.043, 1.39), 0.015)
    jaws = []
    for s in [-1, 1]:
        upper = obj("Capture rail", None, (0, 0, 0), base)
        upper.scale.z = s
        solid(upper, dark, (-3.29, 1, 0.62), (0.16, 1.21, 0.47), 0.03)
        solid(upper, alloy, (-1.69, 0.94, 0.62), (3.31, 0.15, 0.14), 0.025)
        wire(upper, brass, [[(-3.24, 1.49, 0.62), (-0.28, 1, 0.62)]], 0.07)
        solid(upper, alloy, (0.49, 0.84, 0.86), (0.59, 0.24, 0.93), 0.04)
        solid(upper, black, (0.49, 0.71, 0.9), (0.4, 0.06, 0.76), 0.018)
        for x in (0.334, 0.646):
            tube(upper, steel, (x, 0.628, 0.91), 0.035, 0.788)
            solid(upper, dark, (x, 0.64, 1.29), (0.12, 0.17, 0.082), 0.014)
        for i in range(14):
            tube(upper, black, (0.49, 0.615, 1.25 - i * 0.036), 0.081, 0.018)
        jaw = obj("Linear carriage", None, (0.49, 0, 0), upper)
        jaws.append(jaw)
        solid(jaw, dark, (0, 0.32, 0.205), (0.41, 0.78, 0.228), 0.042)
        solid(jaw, alloy, (0, 0.419, 0.105), (0.324, 0.517, 0.079), 0.022)
        solid(jaw, red if side == 1 else blue, (0, 0.005, 0.209), (0.428, 0.337, 0.206), 0.03)
        solid(jaw, black, (0, -0.167, 0.21), (0.31, 0.014, 0.078), 0.008)
        text(jaw, white, (0, -0.176, 0.208), "PORT   01" if side == 1 else "STBD   02", 0.043).scale = (
            side,
            s,
            1,
        )
        for x in [-0.177, 0.177]:
            screw(jaw, x, -0.162, 0.215, 0.014)
        for i in range(6):
            solid(
                jaw, white, (-0.11 + i * 0.044, -0.165, 0.143), (0.021, 0.005, 0.016), rot=(0, 0.37, 0)
            )
        solid(jaw, black, (0, -0.022, 0.32), (0.287, 0.124, 0.028), 0.012)
        solid(jaw, amber, (0, -0.088, 0.324), (0.2, 0.013, 0.015), 0.004)
        locked = solid(jaw, green, (0, -0.088, 0.324), (0.203, 0.015, 0.017), 0.004)
        if lock_frame is None:
            lock_frame = 81 if side == 1 else 97
        key(locked, lock_frame - 1, scale=(1 if releasing else 0.001,) * 3)
        key(locked, lock_frame, scale=(0.001 if releasing else 1,) * 3)
        ring(jaw, steel, 0.047, 0.122, 0.073, 0.083)
        ring(jaw, brass, 0.012, 0.132, 0.075, 0.016)
        for j in range(3):
            ring(jaw, dark, 0.034 + 0.014 * j, 0.124, 0.12, 0.005)
        for x in (-0.209, 0.209):
            tube(jaw, brass, (x, 0.184, 0.198), 0.052, 0.034, X, 6, 0.003)
        for j in range(3):
            wire(
                jaw,
                [brass, black, black][j],
                [
                    [
                        (-0.14 + j * 0.035, 0.18, 0.315),
                        (-0.18 + j * 0.035, 0.23, 0.426),
                        (-0.15 + j * 0.035, 0.47, 0.42),
                        (-0.11 + j * 0.035, 0.54, 0.316),
                    ]
                ],
                0.014,
            )
    return jaws


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


if __name__ == "__main__":
    for side in (1, -1):
        base = obj("Port" if side == 1 else "Starboard", None, (3.55, -8.36 * side, 1.85 * side))
        base.scale.y = side
        body, jaws = scout(base, side), cradle(base, side)
        for frame in range(1, 121):
            t = (frame - 1) / 24 - (0.66 if side < 0 else 0)
            gap = 1.4 * (1 - smooth(t / 2.52))
            lock = smooth((t - 2.55) / 0.77)
            key(body, frame, location=(0, -gap, 0))
            for jaw in jaws:
                key(jaw, frame, location=(0.49, 0, 0.877 - 0.35 * lock))
        light("Shield bounce", (-1.7, -2.1, 2.95), (0, 0, 0), 72, (0.35, 0.61, 1), 2, 0.35, base)
        light(
            "Service strip", (1.87, -0.38, 1.66), (0.45, 0, 0.65), 38, (1, 0.61, 0.29), 1.25, 0.09, base
        )
        if side == 1:
            light(
                "Inspection lamp",
                (-2.3, -3.5, 0.96),
                (-0.32, -1, 0),
                185,
                (0.75, 0.87, 1),
                1.6,
                0.33,
                base,
            )
            camera(1, "Return", (-3.13, -7.76, 1.92), (-0.19, -0.84, -0.084), 51, 1.15, base)
            camera(45, "Port bushing", (1.12, -1.95, 0.87), (0.485, -0.055, 0.735), 56, 1.65, base)
        else:
            camera(85, "Starboard", (3.34, 10.85, -0.50), (3.953, 8.42, -1.18), 64, 1.85)

    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy, sun.angle, sun.color = 5, 0.009, (1, 0.835, 0.61)
    obj("Sun", sun, (0, 0, 0), rot=(-0.69, 1.04, 0))
    scene.view_settings.exposure = -0.35
    render("capture", 120)
