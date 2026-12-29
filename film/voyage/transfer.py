"""One service vehicle, one customer. Axes in metres, nose at -X."""

from math import cos, sin, tau

import bpy
from closeup import Build, paint
from detail import weather
from yard import Yard


def tanker(k):
    root = k.group("Starship • tanker study", (36, -24, -4))
    root.rotation_euler.x = -0.58
    metal = paint(k, (0.49, 0.53, 0.58), 0.72, 0.32, 0.27)
    graphite = paint(k, (0.026, 0.03, 0.036), 0.24, 0.63)
    barrel, seams, hardware, shield, bells, piping = [Build() for _ in range(6)]
    shell = [
        (0, 0.08),
        (0.44, 0.67),
        (1.6, 1.34),
        (3.8, 2.38),
        (6.3, 3.22),
        (9, 3.92),
        (11.5, 4.33),
        (14.6, 4.5),
        (52, 4.5),
    ]
    barrel.lathe((0, 0, 0), (52, 0, 0), [(x / 52, r) for x, r in shell] + [(1, 4.37), (0.949, 4.37)], 96)
    for i in range(21):
        x = 15.4 + 1.81 * i
        seams.rod((x, 0, 0), (x + 0.072, 0, 0), 4.531, 96)
    # Dark windward tiles run around the underside and taper with the ogive.
    verts, faces = [], []
    for x, r in shell:
        for i in range(49):
            a = 3.35 + 2.72 * i / 48
            v = len(verts)
            verts.append((x, (r + 0.026) * cos(a), (r + 0.026) * sin(a)))
            if v >= 49 and i:
                faces.append((v - 50, v - 49, v, v - 1))
    k.mesh("Windward belly", verts, faces, graphite, root, True)
    for s in (-1, 1):
        for x, r, outline in [
            (8, 3.85, [(-1, -0.38), (2, 2.02), (5, 2.3), (5.5, 0.1), (5.5, -0.35)]),
            (40, 4.35, [(-0.5, 0), (6, 3.9), (11.6, 4.45), (12, 0)]),
        ]:
            flap = [(x + u, s * (r + v), z - 0.16 * v) for z in (-0.175, 0.175) for u, v in outline]
            n = len(outline)
            faces = [tuple(range(n)), tuple(range(n, 2 * n))]
            faces.extend((i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n))
            k.mesh("Body flap", flap, faces, metal, root)
            hardware.rod((x, s * r, 0), (x + outline[-1][0], s * r, 0), 0.265, 18)
            for dx in (1, outline[-1][0] - 0.6):
                seams.rod((x + dx, s * r, 0), (x + dx + 0.36, s * r, 0), 0.31, 18)
    for i in range(6):
        a = tau * i / 6
        r, w = (2.76, 1.31) if i % 2 else (0.95, 0.61)
        y, z = r * cos(a), r * sin(a)
        bells.lathe(
            (49.4, y, z),
            (51.93, y, z),
            [(0, 0.41), (0.31, 0.36), (0.68, 0.77 * w), (1, w), (1, w - 0.06), (0.33, 0.31)],
            36,
        )
        for t in (0.5, 1.0, 1.5, 2):
            hardware.rod((49 + t, y, z), (49 + t + 0.06, y, z), 0.34 + t * w * 0.29, 28)
    for dy in (-0.16, 0.16):
        piping.rod((14.9, dy, 4.53), (49, dy, 4.53), 0.114, 14)
    for x in range(16, 49, 2):
        hardware.box((x, 0, 4.59), (0.14, 0.72, 0.24))
    for b, title, m in [
        (barrel, "Brushed steel", metal),
        (seams, "Welds", k.steel),
        (hardware, "Hinges", k.steel),
        (bells, "Raptor skirts", graphite),
        (piping, "Feed", k.white),
    ]:
        b.make(k, title, m, root)
    # Hull marking on the bare steel.
    tag = bpy.data.curves.new("Tanker number", "FONT")
    tag.body = "S T A R S H I P    /    0 7"
    tag.align_x = tag.align_y = "CENTER"
    tag.size = 1.38
    tag.materials.append(graphite)
    number = k.add(bpy.data.objects.new("Ship ID", tag))
    number.parent = root
    number.location = (28, -4.46, 0.7)
    number.rotation_euler.x = 1.415
    # A fictional adapter on the leeward side for Orion's working fluid.
    boom, collars, lines, lamps = Build(), Build(), Build(), Build()
    for x in (65, 68):
        boom.rod((x, -19.58, -4), (x, -7, -3.15), 0.17, 16)
        for j in range(9):
            y = -19.5 + j * 1.52
            z = -4 + j * 0.104
            boom.rod((x, y, z), (133 - x, y + 1.52, z + 0.104), 0.072, 8)
            collars.rod((x, y, z), (x, y + 0.19, z), 0.216, 16)
    for i, y in enumerate((-19.51, -17, -10, -7.13)):
        z = -4 + 0.068 * (y + 19.51)
        collars.box((66.5, y, z), (3.8, 0.51, 1.24))
        for x in (65, 68):
            collars.rod((x, y - 0.35, z), (x, y + 0.35, z), 0.61, 18)
            lamps.rod((x - 0.14, y, z + 0.64), (x + 0.14, y, z + 0.64), 0.084, 12)
    for dx in (-0.28, 0.28):
        lines.cable(
            [
                (66.5 + dx, -19.55, -4),
                (66.5 + dx, -16.3, -2.36),
                (66.5 + dx, -12, -2.13),
                (66.5 + dx, -7.1, -3.12),
            ],
            0.184,
        )
    boom.make(k, "Transfer truss", k.steel)
    collars.make(k, "Manifolds", k.dark, bevel=0.024)
    lines.make(k, "Jacketed lines", k.white)
    lamps.make(k, "Lock lights", k.cyan)


def make(camera):
    k = Yard((-0.5, -0.58, 0.72))
    weather(k)
    tanker(k)
    distant = k.neighbour(
        (-110, 1150, 486), ("frame", "screen", "02", "03", "05", "fore", "aft", "06", "07")
    )
    distant.rotation_euler.z = -0.30
    views = [
        camera(k, "pair", 1, 144, 36, (-7, -117, 86), (22, -109, 82), (52, -8, 0), (53, -9, 0), -0.08),
        camera(k, "fleet", 1, 84, 32, (50, -84, -20), (45, -80, -16), (51, 0, 7), (47, 0, 10), -0.045),
        camera(k, "line", 1, 144, 38, (48, -18, 15), (60, -15, 14), (65, -13, -3), (67, -14, -3), 0.12),
    ]
    return k, views
